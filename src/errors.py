class TriadorPRUError(Exception):
    def __init__(self, user_message: str) -> None:
        super().__init__(user_message)
        self.user_message = user_message

class InputValidationError(TriadorPRUError):
    """Entrada do usuário ausente ou inválida."""


class ConfigurationError(TriadorPRUError):
    """Configuração de acesso ausente ou malformada."""


class MissingCredentialError(ConfigurationError):
    """Credencial de acesso ao LLM não informada."""


class InvalidCredentialError(TriadorPRUError):
    """Credencial recusada pelo serviço de LLM."""


class LLMTimeoutError(TriadorPRUError):
    """Tempo limite excedido ao aguardar resposta do LLM."""


class LLMConnectionError(TriadorPRUError):
    """Falha de comunicação com o endpoint configurado."""


class LLMUnavailableError(TriadorPRUError):
    """Serviço de LLM ou modelo indisponível no momento."""


class UnexpectedResponseError(TriadorPRUError):
    """Resposta vazia ou fora do contrato JSON esperado."""