from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from game.rolagem_dados import rolar_dado


ATRIBUTOS_PADRAO = ("forca", "destreza", "constituicao", "inteligencia", "sabedoria", "carisma")

PERICIAS_POR_ATRIBUTO = {
    "forca": ["atletismo"],
    "destreza": ["acrobacia", "furtividade", "maos_leves"],
    "inteligencia": ["arcanismo", "historia", "investigacao", "natureza", "religiao"],
    "sabedoria": ["adestrar_animais", "intuicao", "medicina", "percepcao", "sobrevivencia"],
    "carisma": ["atuacao", "enganacao", "intimidacao", "persuasao"],
}


@dataclass(slots=True)
class ResultadoRolagemAvancada:
    total: int
    natural: int
    modificador: int
    dificuldade: int | None
    sucesso: bool | None
    margem: int | None
    grau: str
    efeito_narrativo: str
    texto: str


def _classificar_resultado(natural: int, total: int, dificuldade: int | None) -> tuple[int | None, str, str, bool | None]:
    if dificuldade is None:
        return None, "indefinido", "Sem dificuldade definida.", None
    margem = total - dificuldade
    if natural == 20:
        return margem, "sucesso_critico", "Sucesso crítico. A cena se abre com vantagem clara.", True
    if natural == 1:
        return margem, "falha_critica", "Falha crítica. A tentativa piora a situação.", False
    if margem >= 5:
        return margem, "sucesso_alto", "Sucesso forte. A ação avança com impacto visível.", True
    if margem >= 0:
        return margem, "sucesso", "Sucesso. A ação funciona como esperado.", True
    if margem >= -2:
        return margem, "falha_parcial", "Falha parcial. Você não consegue tudo, mas algo útil acontece.", False
    return margem, "falha", "Falha. A ação não produz o resultado desejado.", False


def calcular_modificador(valor: int) -> int:
    return (valor - 10) // 2


def calcular_bonus_proficiencia(nivel: int) -> int:
    return 2 + ((nivel - 1) // 4)


def calcular_percepcao_passiva(sabedoria: int, bonus_proficiencia: int = 0, proficiente: bool = False) -> int:
    return 10 + calcular_modificador(sabedoria) + (bonus_proficiencia if proficiente else 0)


def calcular_pericia(
    atributos: dict[str, int],
    pericia: str,
    nivel: int,
    proficiencias: list[str] | None = None,
    dificuldade: int | None = None,
    vantagem: bool = False,
    desvantagem: bool = False,
) -> ResultadoRolagemAvancada:
    proficiencias = proficiencias or []
    atributo_base = next((atributo for atributo, pericias in PERICIAS_POR_ATRIBUTO.items() if pericia in pericias), "sabedoria")
    modificador = calcular_modificador(atributos.get(atributo_base, 10))
    if pericia in proficiencias:
        modificador += calcular_bonus_proficiencia(nivel)
    rolagens: list[int] = []
    if vantagem or desvantagem:
        rolagens = [rolar_dado(20).valor_natural, rolar_dado(20).valor_natural]
        natural = max(rolagens) if vantagem else min(rolagens)
    else:
        natural = rolar_dado(20).valor_natural
    total = natural + modificador
    margem, grau, efeito_narrativo, sucesso = _classificar_resultado(natural, total, dificuldade)
    texto = f"{pericia} {natural} + {modificador:+d} = {total}"
    return ResultadoRolagemAvancada(
        total=total,
        natural=natural,
        modificador=modificador,
        dificuldade=dificuldade,
        sucesso=sucesso,
        margem=margem,
        grau=grau,
        efeito_narrativo=efeito_narrativo,
        texto=texto,
    )


def calcular_salvaguarda(
    atributos: dict[str, int],
    atributo: str,
    nivel: int,
    proficiencias: list[str] | None = None,
    dificuldade: int | None = None,
    vantagem: bool = False,
    desvantagem: bool = False,
) -> ResultadoRolagemAvancada:
    proficiencias = proficiencias or []
    modificador = calcular_modificador(atributos.get(atributo, 10))
    if atributo in proficiencias:
        modificador += calcular_bonus_proficiencia(nivel)
    if vantagem or desvantagem:
        rolagens = [rolar_dado(20).valor_natural, rolar_dado(20).valor_natural]
        natural = max(rolagens) if vantagem else min(rolagens)
    else:
        natural = rolar_dado(20).valor_natural
    total = natural + modificador
    margem, grau, efeito_narrativo, sucesso = _classificar_resultado(natural, total, dificuldade)
    texto = f"{atributo} {natural} + {modificador:+d} = {total}"
    return ResultadoRolagemAvancada(
        total=total,
        natural=natural,
        modificador=modificador,
        dificuldade=dificuldade,
        sucesso=sucesso,
        margem=margem,
        grau=grau,
        efeito_narrativo=efeito_narrativo,
        texto=texto,
    )
