from collections.abc import Mapping

from src.config import load_config
from src.llm_client import LLMClient, OpenAILLMClient
from src.prompt_builder import build_messages
from src.response_parser import (
    PRUAnalysis,
    format_analysis_markdown,
    parse_analysis_response,
)


class PRUAnalyzerService:
    def __init__(self, client: LLMClient) -> None:
        self._client = client

    def analyze(self, pru_text: str | None) -> PRUAnalysis:
        messages = build_messages(pru_text)
        raw_response = self._client.complete(messages)
        return parse_analysis_response(raw_response)

    def analyze_formatted(self, pru_text: str | None) -> str:
        analysis = self.analyze(pru_text)
        return format_analysis_markdown(analysis)


def analyze_pru_from_env(
    pru_text: str | None,
    environ: Mapping[str, str] | None = None,
) -> str:
    """Carrega configuração do ambiente, executa a triagem e retorna a resposta formatada."""
    config = load_config(environ)
    client = OpenAILLMClient(config)
    service = PRUAnalyzerService(client)
    return service.analyze_formatted(pru_text)