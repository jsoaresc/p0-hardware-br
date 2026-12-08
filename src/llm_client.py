from typing import Protocol

import openai

from src.config import LLMConfig
from src.errors import (
    InvalidCredentialError,
    LLMConnectionError,
    LLMTimeoutError,
    LLMUnavailableError,
    UnexpectedResponseError,
)


class LLMClient(Protocol):
    def complete(self, messages: list[dict[str, str]]) -> str:
        """Envia mensagens ao modelo e retorna o conteúdo textual bruto."""


class OpenAILLMClient:
    def __init__(self, config: LLMConfig) -> None:
        self._config = config
        self._client = openai.OpenAI(
            base_url=config.base_url,
            api_key=config.api_key,
            http_client=openai.DefaultHttpxClient(verify=config.verify_ssl),
            timeout=config.timeout,
        )

    def complete(self, messages: list[dict[str, str]]) -> str:
        try:
            response = self._client.chat.completions.create(
                model=self._config.model,
                messages=messages,
            )
        except (openai.AuthenticationError, openai.PermissionDeniedError) as exc:
            raise InvalidCredentialError(
                "Falha de autenticação: a credencial configurada em LLM_API_KEY "
                "foi recusada pelo serviço de LLM."
            ) from exc
        except openai.APITimeoutError as exc:
            raise LLMTimeoutError(
                "Tempo limite excedido ao aguardar resposta do LLM. "
                "Se o serviço acabou de iniciar, aguarde alguns instantes e tente novamente."
            ) from exc
        except openai.NotFoundError as exc:
            raise LLMUnavailableError(
                "Modelo ou endpoint não encontrado no serviço de LLM. "
                "Verifique o valor configurado em LLM_MODEL e LLM_BASE_URL."
            ) from exc
        except openai.APIConnectionError as exc:
            raise LLMConnectionError(
                "Não foi possível conectar ao serviço de LLM. "
                "Verifique se o serviço está ativo e se LLM_BASE_URL está correto."
            ) from exc
        except (openai.InternalServerError, openai.RateLimitError, openai.APIStatusError) as exc:
            raise LLMUnavailableError(
                "O serviço de LLM está temporariamente indisponível ou retornou erro interno. "
                "Tente novamente em alguns instantes."
            ) from exc
        except openai.APIError as exc:
            raise LLMUnavailableError(
                "Ocorreu uma falha inesperada na comunicação com o serviço de LLM."
            ) from exc

        choices = getattr(response, "choices", None)
        if not choices:
            raise UnexpectedResponseError(
                "O LLM retornou uma resposta sem conteúdo utilizável."
            )

        message = getattr(choices[0], "message", None)
        content = getattr(message, "content", None)
        if not isinstance(content, str) or not content.strip():
            raise UnexpectedResponseError(
                "O LLM retornou uma resposta vazia. Tente enviar o texto novamente."
            )

        return content