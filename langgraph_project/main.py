from __future__ import annotations

import sys
from pathlib import Path

import uvicorn

# Add the current directory to Python path to handle imports
sys.path.insert(0, str(Path(__file__).parent))

from config import ConfigError, get_settings


def main() -> None:
    try:
        settings = get_settings()
    except ConfigError as exc:
        message = (
            "\n服务启动失败：环境变量配置错误。\n\n"
            f"{exc}\n"
        )
        print(message, file=sys.stderr)
        sys.exit(1)

    uvicorn.run(
        "api:app",
        host=settings.host,
        port=settings.port,
        reload=settings.reload,
    )


if __name__ == "__main__":
    main()
