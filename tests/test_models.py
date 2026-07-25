from __future__ import annotations

from dataclasses import replace

from langchain_core.messages import AIMessage

from src import models


def test_ollama_factory_uses_configured_local_model(test_settings, monkeypatch):
    captured = {}

    class DummyChatOllama:
        def __init__(self, **kwargs):
            captured.update(kwargs)

    monkeypatch.setattr(models, "ChatOllama", DummyChatOllama)
    adapter = models.create_vlm(test_settings)

    assert isinstance(adapter, models.OllamaVLM)
    assert captured["model"] == "qwen3-vl:2b-instruct"
    assert captured["base_url"] == "http://127.0.0.1:11434"
    assert captured["reasoning"] is False
    assert captured["validate_model_on_init"] is True
    assert captured["num_predict"] == 512
    assert captured["sync_client_kwargs"] == {
        "timeout": test_settings.vlm_timeout_seconds
    }


def test_ollama_empty_answer_retries_with_text_context(test_settings):
    responses = [
        AIMessage(content="", response_metadata={"done_reason": "length"}),
        AIMessage(content="Recovered grounded answer [1]."),
    ]

    class DummyModel:
        def __init__(self):
            self.calls = 0
            self.messages = []

        def invoke(self, messages, **kwargs):
            self.messages.append(messages)
            response = responses[self.calls]
            self.calls += 1
            return response

    adapter = object.__new__(models.OllamaVLM)
    adapter.settings = replace(
        test_settings,
        vlm_model="qwen3-vl:2b-thinking",
        ollama_model="qwen3-vl:2b-thinking",
    )
    adapter._model = DummyModel()

    answer = adapter.answer_multimodal(
        question="What is in the image?",
        context="[1] Visual analysis: a horse in a field.",
        images=[],
    )

    assert answer == "Recovered grounded answer [1]."
    assert adapter._model.calls == 2
    first_prompt = adapter._model.messages[0][1].content[0]["text"]
    retry_prompt = adapter._model.messages[1][1].content
    assert first_prompt.startswith("/no_think")
    assert retry_prompt.startswith("/no_think")
