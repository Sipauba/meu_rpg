from __future__ import annotations

import logging
from pathlib import Path

from app.configuracao import PASTA_LOGS


def configurar_logging() -> None:
    PASTA_LOGS.mkdir(parents=True, exist_ok=True)
    arquivo_log = PASTA_LOGS / "cronicas_do_abismo.log"
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        handlers=[
            logging.FileHandler(arquivo_log, encoding="utf-8"),
            logging.StreamHandler(),
        ],
    )

