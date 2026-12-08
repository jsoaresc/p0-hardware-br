from dataclasses import dataclass
import json
import re

from src.errors import UnexpectedResponseError

ALLOWED_CLASSIFICATIONS = {
    "qualitativa": "Qualitativa",
    "quantitativa": "Quantitativa",
    "mista/ambígua": "Mista/Ambígua",
    "mista/ambigua": "Mista/Ambígua",
    "mista": "Mista/Ambígua",
    "ambígua": "Mista/Ambígua",
    "ambigua": "Mista/Ambígua",
}

_FENCE_PATTERN = re.compile(r"^```(?:json)?\s*(.*?)\s*```$", re.DOTALL | re.IGNORECASE)


@dataclass(frozen=True)
class PRUAnalysis:
    classificacao: str
    justificativa: str
    indicadores: list[str]
    ponto_de_atencao: str


def _strip_code_fences(raw_text: str) -> str:
    cleaned = raw_text.strip()
    match = _FENCE_PATTERN.match(cleaned)
    if match:
        return match.group(1).strip()
    return cleaned


def _require_non_empty_str(data: dict, field: str) -> str:
    value = data.get(field)
    if not isinstance(value, str) or not value.strip():
        raise UnexpectedResponseError(
            f"A resposta do LLM veio em formato inesperado (campo '{field}' ausente ou vazio)."
        )
    return value.strip()


def parse_analysis_response(raw_text: str | None) -> PRUAnalysis:
    if not isinstance(raw_text, str) or not raw_text.strip():
        raise UnexpectedResponseError(
            "O LLM retornou uma resposta vazia. Tente novamente."
        )

    cleaned = _strip_code_fences(raw_text)

    try:
        payload = json.loads(cleaned)
    except json.JSONDecodeError as exc:
        raise UnexpectedResponseError(
            "O LLM não respondeu no formato JSON esperado. Tente novamente."
        ) from exc

    if not isinstance(payload, dict):
        raise UnexpectedResponseError(
            "A resposta do LLM veio em formato inesperado (objeto JSON inválido)."
        )

    raw_classificacao = _require_non_empty_str(payload, "classificacao")
    classificacao = ALLOWED_CLASSIFICATIONS.get(raw_classificacao.lower())
    if not classificacao:
        raise UnexpectedResponseError(
            "A resposta do LLM trouxe uma classificação fora das categorias permitidas."
        )

    justificativa = _require_non_empty_str(payload, "justificativa")
    ponto_de_atencao = _require_non_empty_str(payload, "ponto_de_atencao")

    raw_indicadores = payload.get("indicadores")
    if not isinstance(raw_indicadores, list) or not all(
        isinstance(item, str) and item.strip() for item in raw_indicadores
    ):
        raise UnexpectedResponseError(
            "A resposta do LLM veio em formato inesperado (campo 'indicadores' inválido)."
        )

    indicadores = [item.strip() for item in raw_indicadores]

    return PRUAnalysis(
        classificacao=classificacao,
        justificativa=justificativa,
        indicadores=indicadores,
        ponto_de_atencao=ponto_de_atencao,
    )


def format_analysis_markdown(analysis: PRUAnalysis) -> str:
    indicadores_str = (
        ", ".join(analysis.indicadores) if analysis.indicadores else "Nenhum identificado"
    )
    return (
        f"- **Classificação:** {analysis.classificacao}\n"
        f"- **Justificativa:** {analysis.justificativa}\n"
        f"- **Indicadores/Elementos identificados:** {indicadores_str}\n"
        f"- **Ponto de atenção:** {analysis.ponto_de_atencao}"
    )