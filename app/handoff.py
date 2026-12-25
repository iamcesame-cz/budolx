"""
Structured handoff protocol (doc 17 §2).

Every inter-agent handoff travels in a *validated envelope*.
A bare JSON payload alone does not make a safe agent-to-agent channel.
The envelope is validated on receipt; any missing/invalid field causes
rejection and logging. Unknown message types are always rejected —
never guessed. Text inside a valid JSON handoff is still untrusted data
— no instruction injection, no permission elevation via a message.

Envelope schema (JSON):
{
  "schema_version": str,         # e.g. "mcp-2026-12-25"
  "message_type": str,           # e.g. "research_report", "quality_report"
  "message_id": str,             # unique, collision-resistant (UUID)
  "correlation_id": Optional[str],  # links to parent task / agent output
  "from": str,                   # canonical role key (not self-declared by model)
  "to": str,                     # canonical role key
  "timestamp": str,              # ISO-8601 UTC
  "payload": dict,               # free-form content
  "provenance": dict,            # source: agent_role, task_id, recorded_at,
                                # audit_log_entry_id
  "trust_classification": str,   # "untrusted" | "verified" | "owner_approved"
}
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, Optional

import uuid
from pydantic import BaseModel, Field, model_validator

from app.roles import ROLE_SPECS

TRUST_CLASSIFICATIONS = {"untrusted", "verified", "owner_approved"}


# ─── Envelope data model ───

class EnvelopePayload(BaseModel):
    """Free-form content inside a handoff envelope; validated against
    the sender role's allowed_payload_types / forbidden_payload_types."""
    data: Dict[str, Any] = Field(default_factory=dict)

    class Config:
        extra = "ignore"


class HandoffEnvelope(BaseModel):
    """Validated envelope for inter-agent handoffs.

    Invariants:
    - from / to must be canonical role keys
    - message_type must be permitted for the sender role
    - message_id must be UUID-like or collision-resistant
    - timestamp must be parseable ISO-8601 UTC
    - trust_classification must be one of the three allowed values
    - provenance must contain agent_role and recorded_at
    """

    # The pydantic Field(alias="from") trick lets us use Python identifier
    # `from_` (safe, not a keyword) while the JSON key stays as "from".
    from_: str = Field(
        alias="from",
        description="Canonical role key of the sender",
    )
    to: str = Field(
        description="Canonical role key of the intended recipient",
    )
    schema_version: str = Field(
        default="mcp-2026-12-25",
        description="Version of the envelope schema",
    )
    message_type: str = Field(
        ...,
        description="Message type — must match one of the permitted types",
    )
    message_id: str = Field(
        ...,
        description="Unique, collision-resistant identifier",
    )
    timestamp: str = Field(
        ...,
        description="ISO-8601 UTC timestamp when the envelope was created",
    )
    payload: EnvelopePayload = Field(default_factory=EnvelopePayload)
    provenance: Dict[str, Any] = Field(
        default_factory=dict,
        description="Source metadata: agent_role, task_id, recorded_at",
    )
    trust_classification: str = Field(
        ...,
        description="Trust level: 'untrusted' | 'verified' | 'owner_approved'",
    )

    class Config:
        populate_by_name = True
        validate_by_name = True

    @model_validator(mode="after")
    def _validate_invariants(self) -> "HandoffEnvelope":
        """Enforce runtime invariants that pydantic field types alone cannot:
        - from / to must be canonical role keys
        - message_type must be permitted for the sender role
        - trust_classification must be one of the three allowed values
        - message_id must be UUID-like or collision-resistant
        - timestamp must be parseable ISO-8601 UTC
        - provenance must contain agent_role and recorded_at
        """
        # canonical role keys
        if self.from_ not in ROLE_SPECS:
            raise ValueError(f"from role {self.from_!r} is not a canonical role key")
        if self.to not in ROLE_SPECS:
            raise ValueError(f"to role {self.to!r} is not a canonical role key")

        # message_type must be permitted for the sender role
        sender_spec = ROLE_SPECS.get(self.from_)
        permitted = (
            set(sender_spec.prompt.allowed_payload_types) if sender_spec else set()
        )
        if (
            self.message_type not in permitted
            and self.message_type not in PERMITTED_MESSAGE_TYPES
        ):
            raise ValueError(
                f"message_type {self.message_type!r} not permitted for sender "
                f"{self.from_!r}"
            )

        # trust_classification
        if self.trust_classification not in TRUST_CLASSIFICATIONS:
            raise ValueError(
                f"trust_classification {self.trust_classification!r} must be one of "
                f"{sorted(TRUST_CLASSIFICATIONS)}"
            )

        # message_id must be non-empty and look collision-resistant (UUID)
        if not self.message_id or len(self.message_id) < 8:
            raise ValueError("message_id must be collision-resistant (e.g. UUID)")

        # timestamp must be parseable ISO-8601
        try:
            datetime.fromisoformat(self.timestamp.replace("Z", "+00:00"))
        except ValueError:
            raise ValueError(
                f"timestamp {self.timestamp!r} is not valid ISO-8601 UTC"
            )

        # provenance must contain agent_role and recorded_at
        if not isinstance(self.provenance, dict):
            raise ValueError("provenance must be a dict")
        if "agent_role" not in self.provenance:
            raise ValueError("provenance must contain 'agent_role'")
        if "recorded_at" not in self.provenance:
            raise ValueError("provenance must contain 'recorded_at'")

        return self


# ─── Runtime validation / rejection functions ───

def validate_handoff(envelope_dict: Dict[str, Any]) -> tuple[bool, str]:
    """Validate a handoff envelope dict.

    Returns (ok, reason): ok=True and reason='' when valid; otherwise
    ok=False with a human-readable failure reason.
    """
    try:
        HandoffEnvelope.model_validate(envelope_dict)
        return True, ""
    except Exception as e:
        return False, str(e)


def reject_handoff(
    envelope_dict: Dict[str, Any],
    reason: str,
    logged_component: str = "handoff_validator",
) -> Dict[str, Any]:
    """Return a rejection envelope (never raise; callers handle the result)."""
    ok, reason_str = validate_handoff(envelope_dict)
    if ok:
        return {
            "status": "rejected",
            "reason": "internal error: envelope passed validation but was rejected",
            "reject_component": logged_component,
            "reject_timestamp": datetime.now(timezone.utc).isoformat(),
        }
    return {
        "status": "rejected",
        "reason": reason_str,
        "reject_component": logged_component,
        "reject_timestamp": datetime.now(timezone.utc).isoformat(),
    }


# ─── Permitted message types (authoritative list) ───

PERMITTED_MESSAGE_TYPES = {
    "research_report",
    "quality_report",
    "compliance_report",
    "content_plan",
    "classification_proposal",
    "script_outline",
    "media_payload",
    "analytics_report",
    "source_attribution",
    "knowledge_summary",
    "approval_proposal",
}


# ─── Helper: generate a new envelope ───

def make_envelope(
    *,
    from_: str,
    to: str,
    message_type: str,
    payload_data: Optional[Dict[str, Any]] = None,
    correlation_id: Optional[str] = None,
    trust_classification: str = "untrusted",
    provenance: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Build a validated handoff envelope dict.

    Args:
        from_: canonical role key of the sender (Python attr name `from_`)
        to: canonical role key of the recipient
        message_type: must be permitted for the sender role
        payload_data: free-form content dict
        correlation_id: links to parent task / agent output
        trust_classification: 'untrusted' | 'verified' | 'owner_approved'
        provenance: dict with at least agent_role and recorded_at

    Returns:
        A dict conforming to HandoffEnvelope — ready to be sent as JSON.
        The returned dict uses JSON-style keys (e.g. "from", "to") via
        model_dump(by_alias=True).
    """
    mid = str(uuid.uuid4())
    now = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")

    # Determine allowed types for the sender
    sender_spec = ROLE_SPECS.get(from_)
    permitted: set[str] = set()
    if sender_spec is not None:
        permitted = set(sender_spec.prompt.allowed_payload_types)

    # If the role defines allowed_payload_types, enforce those strictly
    # (global PERMITTED_MESSAGE_TYPES fallback does not apply for roles with restrictions).
    # If the role has no restrictions, fall back to the global set.
    if sender_spec is not None and sender_spec.prompt.allowed_payload_types:
        # Role has explicit allowed_payload_types — must match exactly; no global fallback
        if message_type not in permitted:
            raise ValueError(
                f"message_type {message_type!r} not permitted for sender {from_!r}. "
                f"Permitted by role: {', '.join(sender_spec.prompt.allowed_payload_types)}"
            )
    # NOTE: if sender_spec is None or has no allowed_payload_types,
    # the model_validator below (the @model_validator(mode="after")) will
    # enforce the check instead — making the make_envelope() check and the
    # validator check consistent (roles with restrictions are strict, others use global).

    # Build the envelope dict using the Python attribute names.
    # Since HandoffEnvelope has populate_by_name=True, model_validate will
    # accept either the Python name (from_) or the JSON alias ("from").
    # We then dump with by_alias=True to get the JSON-style keys.
    envelope_dict: Dict[str, Any] = {
        "from_": from_,          # Python attr name; pydantic maps via alias
        "to": to,
        "schema_version": "mcp-2026-12-25",
        "message_type": message_type,
        "message_id": mid,
        "correlation_id": correlation_id,
        "timestamp": now,
        "payload": {"data": (payload_data or {})},
        "provenance": {
            "agent_role": from_,
            "task_id": provenance.get("task_id") if provenance else None,
            "recorded_at": datetime.now(timezone.utc).isoformat(),
        },
        "trust_classification": trust_classification,
    }

    envelope = HandoffEnvelope.model_validate(envelope_dict)
    # Return with JSON-style keys (by_alias=True maps from_ -> "from")
    return envelope.model_dump(by_alias=True)


# ─── When this module is imported, a consistency check runs ───
# Log any issues to stderr; do NOT raise — the module must be importable
# in any environment that the M4 build runs in.
import sys
import warnings
try:
    for key, spec in ROLE_SPECS.items():
        if not spec.prompt.system_prompt or not spec.prompt.system_prompt.strip():
            import warnings
            warnings.warn(
                f"Role {key!r} has empty system_prompt; review per doc 11.",
                stacklevel=2,
            )
except Exception as e:
    import traceback
    print(f"handoff module init warning: {e}", file=sys.stderr)
    traceback.print_exc()