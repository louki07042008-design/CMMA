from types import SimpleNamespace

import pytest

from backend.app import config
from backend.app.ai import grok_client


def test_unconfigured_grok_uses_explicit_safe_failure(monkeypatch):
    monkeypatch.setattr(config, "XAI_API_KEY", "")
    with pytest.raises(grok_client.GrokUnavailable, match="XAI_API_KEY is not configured"):
        grok_client.generate_response([{"role": "user", "content": "Hello"}])


def test_grok_request_uses_configured_model_and_disables_response_storage(monkeypatch):
    calls = {}

    class FakeResponses:
        def create(self, **kwargs):
            calls["request"] = kwargs
            return SimpleNamespace(output_text="  A contextual demo reply.  ")

    class FakeOpenAI:
        def __init__(self, **kwargs):
            calls["client"] = kwargs
            self.responses = FakeResponses()

    monkeypatch.setattr(config, "XAI_API_KEY", "test-key-not-a-secret")
    monkeypatch.setattr(config, "GROK_MODEL", "test-model")
    monkeypatch.setattr(grok_client, "OpenAI", FakeOpenAI)

    answer = grok_client.generate_response([{"role": "user", "content": "Hello"}])

    assert answer == "A contextual demo reply."
    assert calls["client"]["api_key"] == "test-key-not-a-secret"
    assert calls["request"]["model"] == "test-model"
    assert calls["request"]["store"] is False


def test_provider_errors_are_returned_as_safe_fallback_signals(monkeypatch):
    class FakeResponses:
        def create(self, **_kwargs):
            raise grok_client.OpenAIError("private provider details")

    class FakeOpenAI:
        def __init__(self, **_kwargs):
            self.responses = FakeResponses()

    monkeypatch.setattr(config, "XAI_API_KEY", "test-key")
    monkeypatch.setattr(grok_client, "OpenAI", FakeOpenAI)

    with pytest.raises(grok_client.GrokUnavailable, match="Check the xAI API configuration"):
        grok_client.generate_response([{"role": "user", "content": "Hello"}])
