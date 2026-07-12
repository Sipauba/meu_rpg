from __future__ import annotations

import random
from dataclasses import dataclass


@dataclass(slots=True)
class ResultadoRolagem:
    faces: int
    valor_natural: int
    modificador: int = 0

    @property
    def total(self) -> int:
        return self.valor_natural + self.modificador


def rolar_dado(faces: int, modificador: int = 0) -> ResultadoRolagem:
    return ResultadoRolagem(faces=faces, valor_natural=random.randint(1, faces), modificador=modificador)

