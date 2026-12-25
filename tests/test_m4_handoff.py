"""M4 test: handoff envelope protocol (doc 17 §2)."""
import uuid
from datetime import datetime, timezone
from app.handoff import (
    make_envelope, validate_handoff, reject_handoff, HandoffEnvelope,
    TRUST_CLASSIFICATIONS, PERMITTED_MESSAGE_TYPES,
)
from app.roles import ROLE_SPECS


def _valid():
    return make_envelope(
        from_="product_intelligence",
        to="orchestrator",
        message_type="research_report",
        payload_data={"summary": "hello"},
        provenance={"agent_role": "product_intelligence", "recorded_at": datetime.now(timezone.utc).isoformat()},
    )


def test_make_envelope_valid():
    env = _valid()
    assert env["from"] == "product_intelligence"
    assert env["to"] == "orchestrator"
    assert env["message_type"] == "research_report"
    assert env["trust_classification"] == "untrusted"
    assert uuid.UUID(env["message_id"])
    assert validate_handoff(env)[0] is True


def test_reject_unknown_sender():
    env = _valid()
    env["from"] = "not_a_role"
    ok, reason = validate_handoff(env)
    assert ok is False
    assert "canonical role key" in reason


def test_reject_unknown_recipient():
    env = _valid()
    env["to"] = "ghost"
    ok, _ = validate_handoff(env)
    assert ok is False


def test_reject_unpermitted_message_type():
    env = _valid()
    env["message_type"] = "financial_payload"
    ok, _ = validate_handoff(env)
    assert ok is False


def test_reject_bad_trust_classification():
    env = _valid()
    env["trust_classification"] = "admin"
    ok, _ = validate_handoff(env)
    assert ok is False


def test_reject_short_message_id():
    env = _valid()
    env["message_id"] = "short"
    ok, _ = validate_handoff(env)
    assert ok is False


def test_reject_bad_timestamp():
    env = _valid()
    env["timestamp"] = "not-a-date"
    ok, _ = validate_handoff(env)
    assert ok is False


def test_reject_missing_provenance():
    env = _valid()
    env["provenance"] = {}
    ok, _ = validate_handoff(env)
    assert ok is False


def test_reject_handoff_returns_reason():
    r = reject_handoff({"from": "x"}, "ignored")
    assert r["status"] == "rejected"
    assert "reason" in r


def test_replay_rejection_by_message_id():
    # Replay = same message_id re-submitted; envelope still validates structurally
    # but callers must track seen ids. Here we assert make_envelope produces unique ids.
    a = _valid()
    b = _valid()
    assert a["message_id"] != b["message_id"]


def test_trust_classifications_set():
    assert TRUST_CLASSIFICATIONS == {"untrusted", "verified", "owner_approved"}


def test_permitted_message_types_subset():
    assert "research_report" in PERMITTED_MESSAGE_TYPES
    assert "publishing_payload" not in PERMITTED_MESSAGE_TYPES


def test_role_restricted_payload_strict():
    # creative_production allowed: media_payload, script_outline
    # financial_payload must be rejected by make_envelope
    try:
        make_envelope(
            from_="creative_production",
            to="orchestrator",
            message_type="financial_payload",
            provenance={"agent_role": "creative_production", "recorded_at": datetime.now(timezone.utc).isoformat()},
        )
        assert False, "expected ValueError"
    except ValueError:
        pass
