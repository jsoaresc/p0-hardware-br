from src.errors import InputValidationError

SYSTEM_PROMPT = """Você é um assistente técnico especializado em triagem de PRUs (avaliações e relatos textuais de produtos).
Analise o texto fornecido pelo usuário e responda APENAS com um objeto JSON válido, sem texto antes ou depois, seguindo exatamente esta estrutura:

{
  "classificacao": "Qualitativa" | "Quantitativa" | "Mista/Ambígua",
  "justificativa": "1 a 2 frases explicando o critério semântico da classificação.",
  "indicadores": ["elemento 1", "elemento 2"],
  "ponto_de_atencao": "Informe apenas se houver ambiguidade ou falta de clareza no texto para classificar; caso contrário, use 'Nenhum'."
}

Regras obrigatórias:
- Use "Qualitativa" quando o relato descrever percepções subjetivas, atributos ou experiências sem métricas mensuráveis.
- Use "Quantitativa" quando o foco principal estiver em medições, valores, quantidades, tempos ou comparações numéricas mensuráveis.
- Use "Mista/Ambígua" quando combinar elementos relevantes dos dois tipos ou não houver clareza suficiente.
- Não classifique como "Quantitativa" apenas pela presença de datas, códigos ou numeração de itens.
- No campo "ponto_de_atencao", não peça dados operacionais de atendimento (como número de pedido ou CPF); foque apenas na clareza do texto para classificação.
- Não invente informações que não estejam no texto."""


def validate_pru_text(pru_text: str | None) -> str:
    if pru_text is None or not isinstance(pru_text, str):
        raise InputValidationError(
            "Entrada inválida: informe o texto de uma PRU para realizar a triagem."
        )

    cleaned = pru_text.strip()
    if not cleaned:
        raise InputValidationError(
            "Entrada vazia: digite ou cole o texto de uma PRU antes de enviar."
        )

    return cleaned


def build_messages(pru_text: str) -> list[dict[str, str]]:
    cleaned_text = validate_pru_text(pru_text)
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": cleaned_text},
    ]