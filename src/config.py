from collections.abc import Mapping
from dataclasses import dataclass
import os

from src.errors import ConfigurationError, MissingCredentialError

DEFAULT_MODEL = "qwen3.5:9b-q4_K_M"
DEFAULT_TIMEOUT = 300.0


@dataclass(frozen=True)
class LLMConfig:
    base_url: str
    api_key: str
    model: str
    timeout: float = DEFAULT_TIMEOUT
    verify_ssl: bool = False


def _parse_bool(raw_value: str, var_name: str) -> bool:
    normalized = raw_value.strip().lower()
    if normalized in {"true", "1", "yes", "sim"}:
        return True
    if normalized in {"false", "0", "no", "nao", "não"}:
        return False
    raise ConfigurationError(
        f"Configuração inválida: {var_name} deve ser 'true' ou 'false'."
    )


def _parse_timeout(raw_value: str) -> float:
    try:
        timeout = float(raw_value.strip())
    except ValueError as exc:
        raise ConfigurationError(
            "Configuração inválida: LLM_TIMEOUT deve ser um número positivo."
        ) from exc

    if timeout <= 0:
        raise ConfigurationError(
            "Configuração inválida: LLM_TIMEOUT deve ser maior que zero."
        )
    return timeout


def load_config(environ: Mapping[str, str] | None = None) -> LLMConfig:
    env = os.environ if environ is None else environ

    base_url = env.get("LLM_BASE_URL", "").strip()
    if not base_url:
        raise ConfigurationError(
            "Configuração ausente: defina a variável de ambiente LLM_BASE_URL."
        )
    if not (base_url.startswith("http://") or base_url.startswith("https://")):
        raise ConfigurationError(
            "Configuração inválida: LLM_BASE_URL deve começar com 'http://' ou 'https://' "
            "verifique se não há aspas ou espaços extras."
        )

    api_key = env.get("LLM_API_KEY", "").strip()
    if not api_key:
        raise MissingCredentialError(
            "Credencial ausente: defina a variável de ambiente LLM_API_KEY antes de executar."
        )

    model = env.get("LLM_MODEL", DEFAULT_MODEL).strip()
    if not model:
        raise ConfigurationError(
            "Configuração inválida: LLM_MODEL não pode estar vazio."
        )

    raw_timeout = env.get("LLM_TIMEOUT", str(DEFAULT_TIMEOUT))
    timeout = _parse_timeout(raw_timeout)

    raw_verify_ssl = env.get("LLM_VERIFY_SSL", "false")
    verify_ssl = _parse_bool(raw_verify_ssl, "LLM_VERIFY_SSL")

    return LLMConfig(
        base_url=base_url,
        api_key=api_key,
        model=model,
        timeout=timeout,
        verify_ssl=verify_ssl,
    )