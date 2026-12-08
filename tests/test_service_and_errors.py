import json
import unittest
from unittest.mock import MagicMock

import openai

from src.config import LLMConfig
from src.errors import (
    InputValidationError,
    InvalidCredentialError,
    LLMConnectionError,
    LLMTimeoutError,
    LLMUnavailableError,
    UnexpectedResponseError,
)
from src.llm_client import OpenAILLMClient
from src.service import PRUAnalyzerService


class FakeLLMClient:
    def __init__(self, response: str | None = None, error: Exception | None = None) -> None:
        self._response = response
        self._error = error
        self.called = False

    def complete(self, messages: list[dict[str, str]]) -> str:
        self.called = True
        if self._error is not None:
            raise self._error
        return self._response or ""


def _fake_openai_error(error_cls: type[Exception], message: str) -> Exception:
    exc = error_cls.__new__(error_cls)
    Exception.__init__(exc, message)
    return exc


class TestPRUAnalyzerService(unittest.TestCase):
    def test_returns_formatted_result_for_valid_pru(self) -> None:
        raw_json = json.dumps(
            {
                "classificacao": "Mista/Ambígua",
                "justificativa": "Combina avaliação subjetiva e medição de autonomia.",
                "indicadores": ["ótimo acabamento", "14 horas de uso"],
                "ponto_de_atencao": "Nenhum",
            },
            ensure_ascii=False,
        )
        client = FakeLLMClient(response=raw_json)
        service = PRUAnalyzerService(client)

        result = service.analyze_formatted(
            "Ótimo acabamento e a bateria aguentou 14 horas de uso."
        )

        self.assertTrue(client.called)
        self.assertIn("**Classificação:** Mista/Ambígua", result)
        self.assertIn("14 horas de uso", result)

    def test_blocks_empty_input_before_calling_llm(self) -> None:
        client = FakeLLMClient(response="{}")
        service = PRUAnalyzerService(client)

        with self.assertRaises(InputValidationError):
            service.analyze_formatted("   ")

        self.assertFalse(client.called)

    def test_propagates_simulated_invalid_credential_error(self) -> None:
        client = FakeLLMClient(
            error=InvalidCredentialError("Credencial recusada pelo serviço.")
        )
        service = PRUAnalyzerService(client)

        with self.assertRaises(InvalidCredentialError):
            service.analyze_formatted("Produto chegou em 2 dias.")


class TestOpenAILLMClientErrorMapping(unittest.TestCase):
    def _build_client_with_mock(self, side_effect: Exception) -> OpenAILLMClient:
        client = OpenAILLMClient.__new__(OpenAILLMClient)
        client._config = LLMConfig(
            base_url="https://llm.exemplo.local:9001/v1",
            api_key="chave-simulada",
            model="qwen3.5:9b-q4_K_M",
        )
        sdk_mock = MagicMock()
        sdk_mock.chat.completions.create.side_effect = side_effect
        client._client = sdk_mock
        return client

    def test_maps_authentication_error_to_invalid_credential(self) -> None:
        client = self._build_client_with_mock(
            _fake_openai_error(openai.AuthenticationError, "401 Unauthorized")
        )
        with self.assertRaises(InvalidCredentialError):
            client.complete([{"role": "user", "content": "teste"}])

    def test_maps_timeout_error(self) -> None:
        client = self._build_client_with_mock(
            _fake_openai_error(openai.APITimeoutError, "Request timed out")
        )
        with self.assertRaises(LLMTimeoutError):
            client.complete([{"role": "user", "content": "teste"}])

    def test_maps_connection_error(self) -> None:
        client = self._build_client_with_mock(
            _fake_openai_error(openai.APIConnectionError, "Connection failed")
        )
        with self.assertRaises(LLMConnectionError):
            client.complete([{"role": "user", "content": "teste"}])

    def test_maps_not_found_and_server_errors_to_unavailable(self) -> None:
        for error_cls in (openai.NotFoundError, openai.InternalServerError):
            client = self._build_client_with_mock(
                _fake_openai_error(error_cls, "Service error")
            )
            with self.assertRaises(LLMUnavailableError):
                client.complete([{"role": "user", "content": "teste"}])

    def test_rejects_empty_choices_from_sdk(self) -> None:
        client = OpenAILLMClient.__new__(OpenAILLMClient)
        client._config = LLMConfig(
            base_url="https://llm.exemplo.local:9001/v1",
            api_key="chave-simulada",
            model="qwen3.5:9b-q4_K_M",
        )
        sdk_mock = MagicMock()
        sdk_mock.chat.completions.create.return_value = MagicMock(choices=[])
        client._client = sdk_mock

        with self.assertRaises(UnexpectedResponseError):
            client.complete([{"role": "user", "content": "teste"}])


if __name__ == "__main__":
    unittest.main()