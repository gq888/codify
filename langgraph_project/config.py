from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
SHARED_ENV_PATH = BASE_DIR / "langserve_project" / ".env"


class ConfigError(Exception):
    """Raised when required environment variables are missing or invalid."""


@dataclass
class Settings:
    host: str
    port: int
    reload: bool
    openai_api_key: str
    openai_temperature: float
    max_tokens: int
    model: str
    openai_base_url: str


_settings: Optional[Settings] = None


def _load_env() -> None:
    """Load environment variables from the shared .env file and current working directory."""
    if SHARED_ENV_PATH.exists():
        load_dotenv(SHARED_ENV_PATH, override=False)
    load_dotenv(override=False)


def _parse_bool(value: str) -> bool:
    return value.strip().lower() in {"1", "true", "yes", "y", "on"}


def _build_error_message(errors: List[str]) -> str:
    lines = [
        "环境配置错误：检测到以下必需参数缺失或格式不正确：",
    ]
    lines.extend(f"- {item}" for item in errors)
    lines.append(
        "请在环境变量或 .env 文件中按上述格式进行配置，例如：\n"
        "  OPENAI_API_KEY=sk-xxxxxx\n"
        "  OPENAI_TEMPERATURE=0.7\n"
        "  MAX_TOKENS=1024\n"
        "配置完成后，请重新启动服务。"
    )
    return "\n".join(lines)


def _load_settings() -> Settings:
    _load_env()
    errors: List[str] = []

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or len(api_key.strip()) < 20:
        errors.append("OPENAI_API_KEY：必须为非空字符串，例如 'sk-xxxxxxxx'。")

    temperature_raw = os.getenv("OPENAI_TEMPERATURE")
    temperature: Optional[float] = None
    if temperature_raw is None:
        errors.append("OPENAI_TEMPERATURE：缺失，示例 '0.7'。")
    else:
        try:
            temperature = float(temperature_raw)
        except ValueError:
            errors.append("OPENAI_TEMPERATURE：必须为浮点数，例如 '0.7'。")

    max_tokens_raw = os.getenv("MAX_TOKENS")
    max_tokens: Optional[int] = None
    if max_tokens_raw is None:
        errors.append("MAX_TOKENS：缺失，示例 '1024'。")
    else:
        try:
            max_tokens = int(max_tokens_raw)
        except ValueError:
            errors.append("MAX_TOKENS：必须为整数，例如 '1024'。")

    host = os.getenv("LANGGRAPH_HOST", "0.0.0.0")
    port_raw = os.getenv("LANGGRAPH_PORT", "8003")
    try:
        port = int(port_raw)
    except ValueError:
        errors.append("LANGGRAPH_PORT：必须为整数，例如 '8003'。")
        port = 8003

    reload_raw = os.getenv("LANGGRAPH_RELOAD", "false")
    reload_flag = _parse_bool(reload_raw)

    if errors:
        raise ConfigError(_build_error_message(errors))

    # type check after validation
    assert api_key is not None
    assert temperature is not None
    assert max_tokens is not None

    return Settings(
        host=host,
        port=port,
        reload=reload_flag,
        openai_api_key=api_key,
        openai_temperature=temperature,
        max_tokens=max_tokens,
        model="Qwen/Qwen3-8B",
        openai_base_url=os.getenv(
            "OPENAI_BASE_URL", "https://api.siliconflow.cn/v1"
        ),
    )


def get_settings() -> Settings:
    """Get validated application settings (singleton)."""
    global _settings
    if _settings is None:
        _settings = _load_settings()
    return _settings
