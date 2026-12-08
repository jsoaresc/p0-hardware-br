import gradio as gr

from src.errors import TriadorPRUError
from src.service import analyze_pru_from_env


def handle_pru_message(pru_text: str, history: list | None = None) -> str:
    del history  # Cada PRU é avaliada de forma independente
    try:
        return analyze_pru_from_env(pru_text)
    except TriadorPRUError as exc:
        return f"**Não foi possível concluir a triagem:** {exc.user_message}"
    except Exception:
        return (
            "**Não foi possível concluir a triagem:** ocorreu um erro inesperado. "
            "Verifique os logs do ambiente e tente novamente."
        )


def build_interface() -> gr.ChatInterface:
    return gr.ChatInterface(
        fn=handle_pru_message,
        title="Triador de PRUs — P0",
        description=(
            "Envie o texto de uma PRU para classificar como Qualitativa, "
            "Quantitativa ou Mista/Ambígua."
        ),
        chatbot=gr.Chatbot(show_label=False, buttons=[]),
    )


if __name__ == "__main__":
    build_interface().launch(
        server_name="0.0.0.0",
        server_port=8080,
        theme=gr.themes.Soft(),
        footer_links=[],
    )