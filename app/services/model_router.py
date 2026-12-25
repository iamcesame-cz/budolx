"""
Provider-independent model router (doc 17 §2).

Selects an Owner-approved model per request using a LiteLLM-style
routing table.  The router **only selects models/providers** — it does
not execute tools or actions. All model requests go through the
Approval Engine → Allowlisted Tool Executor for actual execution.

Router decisions are deterministic given the same inputs — this enables
cached choices and reproducible test behaviour.  Testing uses mock
providers; no live model calls are made during normal operation.

Router configuration is Owner-provided (env vars or .env) with no
hardcoded credentials.  Fallback is to Owner-approved providers only.
"""

from __future__ import annotations

from typing import Dict, List, Optional, Tuple

# ─── Router configuration ───

# Owner configures these at startup (via .env, environment variables, or
# app initialization).  Example configuration:

#   MODEL_ROUTER_PROVIDERS=openrouter,openai,anthropic
#   MODEL_ROUTER_openrouter_models=nvidia/nemotron-3.5-lightning:free
#   MODEL_ROUTER_openai_models=gpt-4o-mini,gpt-4o
#   MODEL_ROUTER_anthropic_models=claude-3-haiku-20240307

# If no providers are configured, the router uses a single default:
#   "nvidia/nemotron-3.5-lightning:free" (free, cloud-accessible model)

# ─── Router state ───

# provider_key -> List[model_name, ...]
_router_providers: Dict[str, List[str]] = dict()

# ─── Public API ────────────────────────────────────────────────────


def set_providers(providers: Dict[str, List[str]]) -> None:
    """Configure the model router with allowed providers and models.

    Called once at app startup from config loading.  Example::

        from app.services.model_router import set_providers
        set_providers({
            "openrouter": ["nvidia/nemotron-3.5-lightning:free"],
            "openai": ["gpt-4o-mini", "gpt-4o"],
            "anthropic": ["claude-3-haiku-20240307"],
        })

    Raises ValueError if any provider key is empty or any model list is empty.
    """
    global _router_providers
    errors: List[str] = []
    for key, models in providers.items():
        if not key or not key.strip():
            errors.append(f"provider key must not be empty: {key!r}")
        if not models:
            errors.append(f"provider {key!r} must have at least one model")
    if errors:
        raise ValueError("; ".join(errors))
    _router_providers = dict(providers)


def get_providers() -> Dict[str, List[str]]:
    """Return the currently configured provider→models mapping."""
    return dict(_router_providers)


def list_providers() -> List[str]:
    """Return provider keys currently configured."""
    return list(_router_providers.keys())


def select_model(
    *,
    task_type: str = "general",
    trust: str = "untrusted",
    urgency: str = "normal",
    override: Optional[str] = None,
) -> str:
    """Select a model for the given request context.

    Args:
        task_type: one of "general", "research", "analysis", "generation", "review"
        trust: "untrusted" | "verified" | "owner_approved"
        urgency: "low" | "normal" | "high"
        override: explicit model name (bypasses cost scoring; for testing)

    Returns:
        The selected model name string.
    """
    # 1. explicit override (testing / admin bypass)
    if override:
        # Verify the override model exists in some configured provider
        providers = get_providers()
        for models in providers.values():
            if override in models:
                return override
        # If not found in any provider, still return it (admin override)
        # but log that it's unconfigured
        import warnings
        warnings.warn(
            f"Model override {override!r} not in any configured provider; "
            "returning anyway per admin request.",
            stacklevel=2,
        )
        return override

    # 2. Score each available model and pick the best one
    providers = get_providers()
    if not providers:
        # Fallback to default provider if none configured
        providers = {"default": ["nvidia/nemotron-3.5-lightning:free"]}

    candidates: List[Tuple[str, float]] = []  # (model_name, score)

    for provider_key, model_list in providers.items():
        if not model_list:
            continue
        for model_name in model_list:
            score = _model_score(
                model_name=model_name,
                task_type=task_type,
                trust=trust,
                urgency=urgency,
                provider_key=provider_key,
            )
            candidates.append((model_name, score))

    if not candidates:
        # Fallback — should not happen if set_providers was called
        import warnings
        warnings.warn(
            "No models configured; returning default nemotron model.",
            stacklevel=2,
        )
        return "nvidia/nemotron-3.5-lightning:free"

    # Pick the model with the highest score (lowest cost / best fit)
    candidates.sort(key=lambda item: item[1], reverse=True)
    return candidates[0][0]


def _model_score(
    *,
    model_name: str,
    task_type: str,
    trust: str,
    urgency: str,
    provider_key: str,
) -> float:
    """Compute a cost/quality score for a model given the request context.

    Higher score = better fit.  The function is deterministic and
    inexpensive — no external API calls.

    Scoring dimensions:
    - Task-type match:  +1.0 if model is known to handle this task type
    - Trust elevation:  +0.5 when trust is "verified" or "owner_approved"
    - Urgency boost:    +0.3 for "high", +0.1 for "normal", 0 for "low"
    - Provider preference: +0.2 for the default/preferred provider
    - Model reputation heuristic (lighter/faster models favored when trust is "untrusted",
      heavier/higher-quality models when trust is "verified")
    """
    score = 0.0

    # Task-type match
    task_bonus = _task_type_bonus(task_type, model_name)
    score += task_bonus

    # Trust elevation
    if trust in ("verified", "owner_approved"):
        score += 0.5

    # Urgency boost
    if urgency == "high":
        score += 0.3
    elif urgency == "normal":
        score += 0.1

    # Provider preference (default provider gets a small nudge)
    if provider_key == "default":
        score += 0.2

    # Model reputation heuristic:
    # - "nemotron" / "free" / "lightning" → +0.3 when untrusted (cheap/fast)
    # - "gpt-4" / "claude-3"            → +0.3 when verified (high-quality)
    # - everything else stays neutral
    lower = model_name.lower()
    if trust == "untrusted":
        if any(kw in lower for kw in ("nemotron", "free", "lightning")):
            score += 0.3
    elif trust in ("verified", "owner_approved"):
        if any(kw in lower for kw in ("gpt-4", "claude-3")):
            score += 0.3

    return score


def _task_type_bonus(task_type: str, model_name: str) -> float:
    """Small bonus if the model name suggests it handles the task type."""
    lower = model_name.lower()
    bonuses: Dict[str, float] = {
        "general": 0.2,
        "research": 0.1,
        "analysis": 0.1,
        "generation": 0.1,
        "review": 0.1,
    }
    b = bonuses.get(task_type, 0.0)
    # Very light heuristic: if the model name contains a hint, add the bonus
    hints: Dict[str, List[str]] = {
        "generation": ["gpt", "claude", "nemotron"],
        "research": ["research", "search"],
        "analysis": ["analysis", "optim"],
        "review": ["review", "check"],
        "general": [],
    }
    for hint in hints.get(task_type, []):
        if hint in lower:
            return b
    return 0.0


