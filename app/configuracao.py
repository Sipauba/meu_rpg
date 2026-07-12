from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


RAIZ_PROJETO = Path(__file__).resolve().parent.parent
PASTA_DADOS = RAIZ_PROJETO / "data"
PASTA_LOGS = PASTA_DADOS / "logs"
CAMINHO_BANCO = PASTA_DADOS / "game.db"


@dataclass(slots=True)
class ConfiguracaoApp:
    nome_jogo: str = "Crônicas do Abismo"
    tema_escuro: bool = True
    animacoes_ativas: bool = True
    som_ativado: bool = False
    volume_musica: int = 70
    volume_efeitos: int = 80
    velocidade_texto: int = 100
    tamanho_fonte: int = 14
    salvamento_automatico: bool = True
    confirmacao_rolagens: bool = False
    modo_dificuldade: str = "equilibrado"
    nivel_detalhamento: str = "normal"
    conteudo_leve: bool = False
    limite_contexto: int = 12
    temperatura_ia: float = 1.0
    custo_estimado_sessao: str = ""
    provedor_ia: str = "fake"
    modelo_ia: str = "gpt-5-nano"
    url_api_ia: str = "https://api.openai.com/v1"
    chave_api_ia: str = ""


def _ler_bool(valor: str | None, padrao: bool) -> bool:
    if valor is None:
        return padrao
    valor_normalizado = valor.strip().lower()
    if valor_normalizado in {"1", "true", "sim", "yes", "on"}:
        return True
    if valor_normalizado in {"0", "false", "nao", "não", "no", "off"}:
        return False
    return padrao


def _ler_int(valor: str | None, padrao: int) -> int:
    if valor is None:
        return padrao
    try:
        return int(valor.strip())
    except (TypeError, ValueError):
        return padrao


def _ler_float(valor: str | None, padrao: float) -> float:
    if valor is None:
        return padrao
    try:
        return float(valor.strip().replace(",", "."))
    except (TypeError, ValueError):
        return padrao


def carregar_variavel_ambiente(caminho: Path | None = None) -> None:
    caminho_arquivo = caminho or (RAIZ_PROJETO / ".env")
    if not caminho_arquivo.exists():
        return
    for linha in caminho_arquivo.read_text(encoding="utf-8").splitlines():
        linha = linha.strip()
        if not linha or linha.startswith("#") or "=" not in linha:
            continue
        chave, valor = linha.split("=", 1)
        chave = chave.strip()
        valor = valor.strip().strip('"').strip("'")
        os.environ.setdefault(chave, valor)


def carregar_configuracao_app() -> ConfiguracaoApp:
    carregar_variavel_ambiente()
    modelo = os.getenv("MODELO_IA", "gpt-5-nano").strip().replace(" ", "-")
    return ConfiguracaoApp(
        nome_jogo=os.getenv("NOME_JOGO", "Crônicas do Abismo"),
        tema_escuro=_ler_bool(os.getenv("TEMA_ESCURO"), True),
        animacoes_ativas=_ler_bool(os.getenv("ANIMACOES_ATIVAS"), True),
        som_ativado=_ler_bool(os.getenv("SOM_ATIVADO"), False),
        volume_musica=_ler_int(os.getenv("VOLUME_MUSICA"), 70),
        volume_efeitos=_ler_int(os.getenv("VOLUME_EFEITOS"), 80),
        velocidade_texto=_ler_int(os.getenv("VELOCIDADE_TEXTO"), 100),
        tamanho_fonte=_ler_int(os.getenv("TAMANHO_FONTE"), 14),
        salvamento_automatico=_ler_bool(os.getenv("SALVAMENTO_AUTOMATICO"), True),
        confirmacao_rolagens=_ler_bool(os.getenv("CONFIRMACAO_ROLAGENS"), False),
        modo_dificuldade=os.getenv("MODO_DIFICULDADE", "equilibrado").strip() or "equilibrado",
        nivel_detalhamento=os.getenv("NIVEL_DETALHAMENTO", "normal").strip() or "normal",
        conteudo_leve=_ler_bool(os.getenv("CONTEUDO_LEVE"), False),
        limite_contexto=_ler_int(os.getenv("LIMITE_CONTEXTO"), 12),
        temperatura_ia=_ler_float(os.getenv("TEMPERATURA_IA"), 1.0),
        custo_estimado_sessao=os.getenv("CUSTO_ESTIMADO_SESSAO", ""),
        provedor_ia=os.getenv("PROVEDOR_IA", "fake"),
        modelo_ia=modelo,
        url_api_ia=os.getenv("URL_API_IA", "https://api.openai.com/v1"),
        chave_api_ia=os.getenv("OPENAI_API_KEY", ""),
    )


def salvar_configuracao_app(configuracao: ConfiguracaoApp, caminho: Path | None = None) -> None:
    caminho_arquivo = caminho or (RAIZ_PROJETO / ".env")
    linhas_existentes: list[str] = []
    if caminho_arquivo.exists():
        linhas_existentes = caminho_arquivo.read_text(encoding="utf-8").splitlines()

    novos_valores = {
        "NOME_JOGO": configuracao.nome_jogo,
        "TEMA_ESCURO": "1" if configuracao.tema_escuro else "0",
        "ANIMACOES_ATIVAS": "1" if configuracao.animacoes_ativas else "0",
        "SOM_ATIVADO": "1" if configuracao.som_ativado else "0",
        "VOLUME_MUSICA": str(configuracao.volume_musica),
        "VOLUME_EFEITOS": str(configuracao.volume_efeitos),
        "VELOCIDADE_TEXTO": str(configuracao.velocidade_texto),
        "TAMANHO_FONTE": str(configuracao.tamanho_fonte),
        "SALVAMENTO_AUTOMATICO": "1" if configuracao.salvamento_automatico else "0",
        "CONFIRMACAO_ROLAGENS": "1" if configuracao.confirmacao_rolagens else "0",
        "MODO_DIFICULDADE": configuracao.modo_dificuldade,
        "NIVEL_DETALHAMENTO": configuracao.nivel_detalhamento,
        "CONTEUDO_LEVE": "1" if configuracao.conteudo_leve else "0",
        "LIMITE_CONTEXTO": str(configuracao.limite_contexto),
        "TEMPERATURA_IA": str(configuracao.temperatura_ia),
        "CUSTO_ESTIMADO_SESSAO": configuracao.custo_estimado_sessao,
        "PROVEDOR_IA": configuracao.provedor_ia,
        "MODELO_IA": configuracao.modelo_ia,
        "URL_API_IA": configuracao.url_api_ia,
        "OPENAI_API_KEY": configuracao.chave_api_ia,
    }

    chaves_escritas = set()
    linhas_novas: list[str] = []
    for linha in linhas_existentes:
        texto = linha.strip()
        if not texto or texto.startswith("#") or "=" not in texto:
            linhas_novas.append(linha)
            continue
        chave, _valor_antigo = texto.split("=", 1)
        chave = chave.strip()
        if chave in novos_valores:
            linhas_novas.append(f"{chave}={novos_valores[chave]}")
            chaves_escritas.add(chave)
        else:
            linhas_novas.append(linha)

    for chave, valor in novos_valores.items():
        if chave not in chaves_escritas:
            linhas_novas.append(f"{chave}={valor}")

    caminho_arquivo.write_text("\n".join(linhas_novas).strip() + "\n", encoding="utf-8")
    os.environ.update(novos_valores)
