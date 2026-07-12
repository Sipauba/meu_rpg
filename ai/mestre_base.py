from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class GameMasterBase(ABC):
    @abstractmethod
    def processar_acao(self, contexto: dict[str, Any], acao_jogador: str) -> dict[str, Any]:
        raise NotImplementedError

