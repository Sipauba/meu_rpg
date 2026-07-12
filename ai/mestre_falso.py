from __future__ import annotations

from typing import Any

from ai.mestre_base import GameMasterBase


class FakeGameMaster(GameMasterBase):
    def processar_acao(self, contexto: dict[str, Any], acao_jogador: str) -> dict[str, Any]:
        acao = acao_jogador.lower().strip()

        if any(palavra in acao for palavra in ["olhar", "examinar", "investigar", "procurar"]):
            return {
                "narracao": "Você observa o ambiente com cuidado. Marcas antigas parecem gravadas na madeira úmida.",
                "falas": [],
                "teste_sugerido": {
                    "necessario": True,
                    "tipo": "pericia",
                    "atributo": "sabedoria",
                    "pericia": "percepcao",
                    "dificuldade": 12,
                    "motivo": "Perceber detalhes escondidos"
                },
                "inicio_combate": False,
                "acoes_sugeridas": ["Aproximar-se", "Questionar um NPC", "Rolar d20"],
                "eventos_sugeridos": [],
                "atualizacoes_de_memoria": []
            }

        if any(palavra in acao for palavra in ["ataco", "ataque", "combate", "golpeio"]):
            return {
                "narracao": "O ar pesa quando a ameaça se aproxima. Um confronto parece inevitável.",
                "falas": [],
                "teste_sugerido": {
                    "necessario": True,
                    "tipo": "ataque",
                    "atributo": "forca",
                    "pericia": None,
                    "dificuldade": 13,
                    "motivo": "Resolver o ataque declarado"
                },
                "inicio_combate": True,
                "acoes_sugeridas": ["Atacar", "Defender", "Recuar"],
                "eventos_sugeridos": [{"tipo": "combate_iniciado"}],
                "atualizacoes_de_memoria": []
            }

        return {
            "narracao": "A resposta do mundo vem em ecos baixos, como se a própria névoa observasse você.",
            "falas": [],
            "teste_sugerido": {
                "necessario": False,
                "tipo": None,
                "atributo": None,
                "pericia": None,
                "dificuldade": None,
                "motivo": None
            },
            "inicio_combate": False,
            "acoes_sugeridas": ["Conversar", "Explorar", "Rolar d20"],
            "eventos_sugeridos": [],
            "atualizacoes_de_memoria": []
        }

