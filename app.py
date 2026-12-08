import os
import gradio as gr
import openai

SYSTEM_PROMPT = """Você é um assistente técnico especializado em triagem de PRUs.
Analise o texto da PRU fornecido pelo usuário e responda exatamente neste formato:

- Classificação: Qualitativa, Quantitativa ou Mista/Ambígua
- Justificativa: 1 a 2 frases explicando o motivo semântico da classificação
- Indicadores/Elementos identificados: lista curta do que pesou na decisão
- **Ponto de atenção:** informe se o texto está vago ou se falta algum dado (ou "Nenhum")

Regras:
- Não classifique como Quantitativa apenas por conter datas, códigos ou numeração de itens.
- Não invente informações que não estejam no texto."""


def create_client():
    base_url = os.getenv("LLM_BASE_URL")
    api_key = os.getenv("LLM_API_KEY")
    timeout = float(os.getenv("LLM_TIMEOUT", "300"))

    if not base_url or not api_key:
        raise ValueError(
            "Configuração ausente: defina LLM_BASE_URL e LLM_API_KEY nas variáveis de ambiente."
        )

    return openai.OpenAI(
        base_url=base_url,
        api_key=api_key,
        http_client=openai.DefaultHttpxClient(verify=False),
        timeout=timeout,
    )


def analyze_pru(pru_text, history):
    client = create_client()
    model = os.getenv("LLM_MODEL", "qwen3.5:9b-q4_K_M")

    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": pru_text},
        ],
    )
    return response.choices[0].message.content


gr.ChatInterface(
    fn=analyze_pru,
    title="Triador de PRUs — P0",
    description="Envie o texto de uma PRU para classificar como Qualitativa, Quantitativa ou Mista.",
    chatbot=gr.Chatbot(show_label=False, buttons=[]),
).launch(
    server_name="0.0.0.0",
    server_port=8080,
    theme=gr.themes.Soft(),
    footer_links=[],
)