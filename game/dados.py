from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Any


@dataclass(slots=True)
class ItemInventario:
    nome: str
    quantidade: int = 1
    descricao: str = ""
    equipado: bool = False
    categoria: str = "geral"
    cura: int = 0


@dataclass(slots=True)
class Personagem:
    nome: str = "Aventureiro"
    classe_personagem: str = "Guerreiro"
    identidade_arquetipo: str = "Guerreiro da Guarda"
    ancestralidade: str = "Humano"
    antecedente: str = "Nômade"
    alinhamento: str = "Neutro"
    pronome: str = "ele/dele"
    origem: str = "Valedouro"
    epiteto: str = ""
    descricao_fisica: str = ""
    personalidade: str = ""
    ideal: str = ""
    vinculo: str = ""
    defeito: str = ""
    historia_pessoal: str = ""
    anotacoes: list[str] = field(default_factory=list)
    nivel: int = 1
    experiencia: int = 0
    pontos_vida_atual: int = 10
    pontos_vida_maximos: int = 10
    classe_armadura: int = 12
    moeda_ouro: int = 0
    local_atual: str = "Taverna da Brasa Baixa"
    inventario: list[ItemInventario] = field(default_factory=lambda: [ItemInventario("Tocha", 2, "Ilumina áreas escuras.")])
    proficiencias: list[str] = field(default_factory=lambda: ["Armas simples", "Armaduras leves"])
    resistencias: list[str] = field(default_factory=list)
    atributos: dict[str, int] = field(default_factory=lambda: {
        "forca": 14,
        "destreza": 12,
        "constituicao": 13,
        "inteligencia": 10,
        "sabedoria": 11,
        "carisma": 10,
    })

    def para_dict(self) -> dict[str, Any]:
        dados = asdict(self)
        dados["inventario"] = [asdict(item) for item in self.inventario]
        return dados

    @classmethod
    def de_dict(cls, dados: dict[str, Any]) -> "Personagem":
        inventario = [ItemInventario(**item) for item in dados.get("inventario", [])]
        return cls(
            nome=dados.get("nome", "Aventureiro"),
            classe_personagem=dados.get("classe_personagem", "Guerreiro"),
            identidade_arquetipo=dados.get("identidade_arquetipo", "Guerreiro da Guarda"),
            ancestralidade=dados.get("ancestralidade", "Humano"),
            antecedente=dados.get("antecedente", "Nômade"),
            alinhamento=dados.get("alinhamento", "Neutro"),
            pronome=dados.get("pronome", "ele/dele"),
            origem=dados.get("origem", "Valedouro"),
            epiteto=dados.get("epiteto", ""),
            descricao_fisica=dados.get("descricao_fisica", ""),
            personalidade=dados.get("personalidade", ""),
            ideal=dados.get("ideal", ""),
            vinculo=dados.get("vinculo", ""),
            defeito=dados.get("defeito", ""),
            historia_pessoal=dados.get("historia_pessoal", ""),
            anotacoes=list(dados.get("anotacoes", [])) if isinstance(dados.get("anotacoes", []), list) else [],
            nivel=dados.get("nivel", 1),
            experiencia=dados.get("experiencia", 0),
            pontos_vida_atual=dados.get("pontos_vida_atual", 10),
            pontos_vida_maximos=dados.get("pontos_vida_maximos", 10),
            classe_armadura=dados.get("classe_armadura", 12),
            moeda_ouro=dados.get("moeda_ouro", 0),
            local_atual=dados.get("local_atual", "Taverna da Brasa Baixa"),
            inventario=inventario,
            proficiencias=dados.get("proficiencias", ["Armas simples", "Armaduras leves"]),
            resistencias=dados.get("resistencias", []),
            atributos=dados.get("atributos", {}),
        )

    def modificador(self, atributo: str) -> int:
        valor = self.atributos.get(atributo, 10)
        return (valor - 10) // 2

    @property
    def experiencia_para_proximo_nivel(self) -> int:
        return max(300, self.nivel * 300)

    @property
    def progresso_experiencia(self) -> int:
        return min(self.experiencia, self.experiencia_para_proximo_nivel)

    @property
    def iniciativa(self) -> int:
        return self.modificador("destreza")

    @property
    def percepcao_passiva(self) -> int:
        return 10 + self.modificador("sabedoria")

    @property
    def bonus_proficiencia(self) -> int:
        return 2 + ((self.nivel - 1) // 4)
