"""M4 test: nine role profiles (doc 11 baseline, doc 17 §2)."""
from app.roles import ROLE_SPECS, list_roles, get_role_spec, can_hand_off_from, requires_owner


EXPECTED_KEYS = {
    "orchestrator",
    "product_intelligence",
    "product_portfolio_manager",
    "content_strategy_scriptwriting",
    "creative_production",
    "quality_risk",
    "compliance_review",
    "audience_growth_intelligence",
    "memory_knowledge_steward",
}

FORBIDDEN = ["publishing", "account_creation", "financial"]


def test_nine_roles_registered():
    assert len(ROLE_SPECS) == 9
    assert set(ROLE_SPECS.keys()) == EXPECTED_KEYS
    assert set(list_roles()) == EXPECTED_KEYS


def test_roles_have_nonempty_prompts():
    for key, spec in ROLE_SPECS.items():
        assert spec.prompt.system_prompt.strip()
        assert spec.prompt.name


def test_roles_trust_claims_false():
    for key, spec in ROLE_SPECS.items():
        assert spec.prompt.trust_claims is False, key


def test_roles_require_owner_approval():
    for key, spec in ROLE_SPECS.items():
        assert spec.requires_owner_approval is True
        assert requires_owner(key) is True


def test_forbidden_tool_categories():
    for key, spec in ROLE_SPECS.items():
        for cat in FORBIDDEN:
            assert cat in spec.prompt.forbidden_tool_categories, (key, cat)


def test_handoff_endpoints_are_canonical():
    for key, spec in ROLE_SPECS.items():
        for ep in spec.handoff_endpoints:
            assert ep in ROLE_SPECS, (key, ep)
        # orchestrator can reach every role
    orch = get_role_spec("orchestrator")
    assert set(orch.handoff_endpoints) == EXPECTED_KEYS - {"orchestrator"}


def test_can_hand_off_from_signature():
    assert can_hand_off_from("orchestrator", "quality_risk") is True
    assert can_hand_off_from("quality_risk", "orchestrator") is True
    assert can_hand_off_from("quality_risk", "memory_knowledge_steward") is False


def test_self_handoff_not_allowed():
    for key in EXPECTED_KEYS:
        assert key not in get_role_spec(key).handoff_endpoints
