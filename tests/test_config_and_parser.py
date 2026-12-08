import json
import unittest

from src.config import load_config
from src.errors import (
    ConfigurationError,
    InputValidationError,
    MissingCredentialError,
    UnexpectedResponseError,
)
from src.prompt_builder import build_messages, validate_pru_text
from src.response_parser import format_analysis_markdown, parse_analysis_response


class TestConfigLoading(unittest.TestCase):
    def test_loads_valid_config(self) -> None:
        config = load_config(
            {
                "LLM_BASE_URL": "https://llm.exemplo.local:9001/v1",
                "LLM_API_KEY": "chave-teste",
                "LLM_MODEL": "qwen3.5:9b-q4_K_M",
                "LLM_TIMEOUT": "120",
                "LLM_VERIFY_SSL": "false",
            }
        )
        self.assertEqual(config.base_url, "https://llm.exemplo.local:9001/v1")
        self.assertEqual(config.model, "qwen3.5:9b-q4_K_M")
        self.assertEqual(config.timeout, 120.0)
        self.assertFalse(config.verify_ssl)

    def test_rejects_missing_base_url(self) -> None:
        with self.assertRaises(ConfigurationError):
            load_config({"LLM_API_KEY": "chave-teste"})

    def test_rejects_base_url_without_protocol(self) -> None:
        with self.assertRaises(ConfigurationError):
            load_config(
                {
                    "LLM_BASE_URL": "llm.exemplo.local:9001/v1",
                    "LLM_API_KEY": "chave-teste",
                }
            )

    def test_rejects_missing_credential(self) -> None:
        with self.assertRaises(MissingCredentialError) as ctx:
            load_config(
                {
                    "LLM_BASE_URL": "https://llm.exemplo.local:9001/v1",
                    "LLM_API_KEY": "   ",
                }
            )
        self.assertIn("LLM_API_KEY", ctx.exception.user_message)

    def test_rejects_invalid_timeout(self) -> None:
        with self.assertRaises(ConfigurationError):
            load_config(
                {
                    "LLM_BASE_URL": "https://llm.exemplo.local:9001/v1",
                    "LLM_API_KEY": "chave-teste",
                    "LLM_TIMEOUT": "-10",
                }
            )


class TestPromptBuilder(unittest.TestCase):
    def test_rejects_empty_and_whitespace_input(self) -> None:
        for invalid in ("", "   \n\t  ", None):
            with self.assertRaises(InputValidationError):
                validate_pru_text(invalid)

    def test_builds_system_and_user_messages(self) -> None:
        messages = build_messages("  A bateria durou 12 horas seguidas.  ")
        self.assertEqual(len(messages), 2)
        self.assertEqual(messages[0]["role"], "system")
        self.assertEqual(messages[1]["role"], "user")
        self.assertEqual(messages[1]["content"], "A bateria durou 12 horas seguidas.")


class TestResponseParser(unittest.TestCase):
    def test_parses_valid_json_inside_markdown_fence(self) -> None:
        payload = {
            "classificacao": "Quantitativa",
            "justificativa": "O relato informa duração mensurável em horas.",
            "indicadores": ["12 horas de bateria"],
            "ponto_de_atencao": "Nenhum",
        }
        raw = f"```json\n{json.dumps(payload, ensure_ascii=False)}\n```"

        analysis = parse_analysis_response(raw)
        formatted = format_analysis_markdown(analysis)

        self.assertEqual(analysis.classificacao, "Quantitativa")
        self.assertIn("**Classificação:** Quantitativa", formatted)
        self.assertIn("12 horas de bateria", formatted)

    def test_rejects_empty_or_non_json_response(self) -> None:
        for raw in ("", "   ", "Classificação: Qualitativa (texto livre)"):
            with self.assertRaises(UnexpectedResponseError):
                parse_analysis_response(raw)

    def test_rejects_disallowed_classification(self) -> None:
        raw = json.dumps(
            {
                "classificacao": "Neutra",
                "justificativa": "Texto fora das categorias esperadas.",
                "indicadores": [],
                "ponto_de_atencao": "Nenhum",
            }
        )
        with self.assertRaises(UnexpectedResponseError):
            parse_analysis_response(raw)


if __name__ == "__main__":
    unittest.main()