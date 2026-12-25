"""M4 test: provider-independent model router (doc 17 §2, S4)."""
import warnings
from app.services.model_router import (
    set_providers, get_providers, list_providers, select_model,
)


def _reset():
    set_providers({"mock": ["mock-model-a", "mock-model-b"]})


def test_set_providers_validation():
    try:
        set_providers({"": ["m"]})
        assert False
    except ValueError:
        pass
    try:
        set_providers({"p": []})
        assert False
    except ValueError:
        pass


def test_select_model_basic():
    _reset()
    m = select_model()
    assert m in ("mock-model-a", "mock-model-b")


def test_select_model_deterministic():
    _reset()
    a = select_model(task_type="research", trust="untrusted", urgency="normal")
    b = select_model(task_type="research", trust="untrusted", urgency="normal")
    assert a == b


def test_override_must_be_configured():
    _reset()
    with warnings.catch_warnings(record=True):
        warnings.simplefilter("always")
        m = select_model(override="mock-model-a")
    assert m == "mock-model-a"


def test_override_unknown_warns():
    _reset()
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        m = select_model(override="not-configured")
    assert m == "not-configured"
    assert any("not in any configured provider" in str(x.message) for x in w)


def test_fallback_when_no_providers():
    set_providers({})
    # set_providers with empty dict is allowed (no validation error on empty)
    m = select_model()
    assert m == "nvidia/nemotron-3.5-lightning:free"


def test_router_does_not_execute_tools():
    # Router only returns a model name string; no tool execution surface.
    _reset()
    result = select_model()
    assert isinstance(result, str)


def test_list_providers():
    _reset()
    assert list_providers() == ["mock"]
    assert get_providers() == {"mock": ["mock-model-a", "mock-model-b"]}
