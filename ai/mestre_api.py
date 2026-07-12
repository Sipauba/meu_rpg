from __future__ import annotations

import json
import logging
from typing import Any
from urllib import error, request

from ai.mestre_base import GameMasterBase

logger = logging.getLogger(__name__)


class ApiGameMaster(GameMasterBase):
    def __init__(self, chave_api: str, url_api: str, modelo: str, temperatura: float = 1.0, limite_contexto: int = 12) -> None:
        self.chave_api = chave_api
        self.url_api = url_api.rstrip("/")
        self.modelo = modelo
        self.temperatura = temperatura
        self.limite_contexto = max(4, limite_contexto)

    def processar_acao(self, contexto: dict[str, Any], acao_jogador: str) -> dict[str, Any]:
        payload = self._montar_payload(contexto, acao_jogador, usar_esforco_minimo=True)
        dados = self._enviar_payload(payload)

        if dados is None:
            payload_sem_esforco = self._montar_payload(contexto, acao_jogador, usar_esforco_minimo=False)
            dados = self._enviar_payload(payload_sem_esforco)

        if dados is None:
            return self._fallback()

        texto = self._extrair_texto(dados)
        if not texto:
            logger.error(
                "Resposta da IA sem texto aproveitavel | chaves=%s",
                list(dados.keys()) if isinstance(dados, dict) else type(dados).__name__,
            )
            if isinstance(dados, dict) and "choices" in dados:
                try:
                    logger.error("Trecho de choice: %s", json.dumps(dados["choices"][0], ensure_ascii=False)[:3000])
                except Exception:
                    logger.error("Nao foi possivel serializar o primeiro choice para inspecao.")
            return self._fallback()

        try:
            retorno = json.loads(self._limpar_json_texto(texto))
        except json.JSONDecodeError:
            logger.error("A IA retornou algo que nao era JSON: %s", texto)
            return self._fallback()

        if isinstance(retorno, dict):
            return self._normalizar_resposta(retorno)
        logger.error("A IA retornou um formato inesperado: %s", type(retorno).__name__)
        return self._fallback()

    def _montar_payload(self, contexto: dict[str, Any], acao_jogador: str, usar_esforco_minimo: bool) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "model": self.modelo,
            "messages": self._montar_mensagens(contexto, acao_jogador),
            "response_format": {"type": "json_object"},
            "max_completion_tokens": 3000,
        }
        if usar_esforco_minimo:
            payload["reasoning_effort"] = "minimal"
        if abs(self.temperatura - 1.0) > 0.001 and not self.modelo.startswith("gpt-5"):
            payload["temperature"] = self.temperatura
        return payload

    def sugerir_atributos_criacao(self, contexto: dict[str, Any]) -> dict[str, Any]:
        mensagens = [
            {
                "role": "system",
                "content": (
                    "Voce e um conselheiro de criacao de personagem de RPG. "
                    "Responda em JSON valido, sem markdown. "
                    "Retorne somente uma sugestao de atributos para um personagem iniciante. "
                    "Os atributos devem ficar entre 8 e 15 e respeitar um limite total de 27 pontos. "
                    "Use o formato: "
                    "{\"atributos_sugeridos\":{\"forca\":0,\"destreza\":0,\"constituicao\":0,\"inteligencia\":0,\"sabedoria\":0,\"carisma\":0},"
                    "\"explicacao\":\"...\",\"foco\":\"...\"}."
                ),
            },
            {
                "role": "user",
                "content": f"Personagem em criacao: {json.dumps(contexto, ensure_ascii=False)}",
            },
        ]
        payload = {
            "model": self.modelo,
            "messages": mensagens,
            "response_format": {"type": "json_object"},
            "max_completion_tokens": 1200,
        }
        if abs(self.temperatura - 1.0) > 0.001 and not self.modelo.startswith("gpt-5"):
            payload["temperature"] = self.temperatura
        dados = self._enviar_payload(payload)
        if dados is None:
            return {}
        texto = self._extrair_texto(dados)
        if not texto:
            return {}
        try:
            retorno = json.loads(self._limpar_json_texto(texto))
        except json.JSONDecodeError:
            logger.error("A IA retornou algo que nao era JSON na sugestao de atributos: %s", texto)
            return {}
        return retorno if isinstance(retorno, dict) else {}

    def sugerir_campos_personagem(self, contexto: dict[str, Any]) -> dict[str, Any]:
        mensagens = [
            {
                "role": "system",
                "content": (
                    "Voce e um assistente de criacao de personagem de RPG. "
                    "Responda em JSON valido, sem markdown. "
                    "Preencha personalidade, ideal, vinculo, defeito e uma pequena historia pessoal coerentes com o contexto. "
                    "Use o formato: "
                    "{\"personalidade\":\"...\",\"ideal\":\"...\",\"vinculo\":\"...\",\"defeito\":\"...\",\"historia_pessoal\":\"...\",\"explicacao\":\"...\"}."
                ),
            },
            {
                "role": "user",
                "content": f"Personagem em criacao: {json.dumps(contexto, ensure_ascii=False)}",
            },
        ]
        payload = {
            "model": self.modelo,
            "messages": mensagens,
            "response_format": {"type": "json_object"},
            "max_completion_tokens": 1400,
        }
        if abs(self.temperatura - 1.0) > 0.001 and not self.modelo.startswith("gpt-5"):
            payload["temperature"] = self.temperatura
        dados = self._enviar_payload(payload)
        if dados is None:
            return {}
        texto = self._extrair_texto(dados)
        if not texto:
            return {}
        try:
            retorno = json.loads(self._limpar_json_texto(texto))
        except json.JSONDecodeError:
            logger.error("A IA retornou algo que nao era JSON na sugestao de campos: %s", texto)
            return {}
        return retorno if isinstance(retorno, dict) else {}

    def _enviar_payload(self, payload: dict[str, Any]) -> dict[str, Any] | None:
        corpo = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        requisicao = request.Request(
            f"{self.url_api}/chat/completions",
            data=corpo,
            headers={
                "Authorization": f"Bearer {self.chave_api}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        try:
            with request.urlopen(requisicao, timeout=30) as resposta:
                return json.loads(resposta.read().decode("utf-8"))
        except error.HTTPError as exc:
            corpo_erro = exc.read().decode("utf-8", errors="replace")
            logger.exception("Erro HTTP ao chamar API de IA: %s - %s", exc.code, corpo_erro)
            return None
        except error.URLError as exc:
            logger.exception("Falha ao chamar API de IA: %s", exc)
            return None

    def _montar_mensagens(self, contexto: dict[str, Any], acao_jogador: str) -> list[dict[str, str]]:
        contexto_limpo = {
            "ultimas_cenas": self._ultimos_itens(contexto.get("narrativa", []), min(6, self.limite_contexto)),
            "ultimos_combate": self._ultimos_itens(contexto.get("historico_combate", []), min(4, self.limite_contexto)),
            "memoria_persistente": self._ultimos_itens(contexto.get("memoria_persistente", []), self.limite_contexto),
            "linha_tempo": self._ultimos_itens(contexto.get("linha_tempo", []), self.limite_contexto),
            "resumo_sessao": self._ultimos_itens(contexto.get("resumo_sessao", []), self.limite_contexto),
            "ramificacoes_historia": self._ultimos_itens(contexto.get("ramificacoes_historia", []), self.limite_contexto),
            "ramificacoes_resumo": contexto.get("ramificacoes_resumo", ""),
            "inventario": self._ultimos_itens(contexto.get("inventario", []), self.limite_contexto),
            "moeda_ouro": contexto.get("moeda_ouro", 0),
            "combate_ativo": contexto.get("combate_ativo", False),
            "status_combate": contexto.get("status_combate", "nenhum"),
            "rodada_atual": contexto.get("rodada_atual", 1),
            "inimigos": self._resumir_inimigos(contexto.get("inimigos_ativos", [])),
            "missao_principal": contexto.get("missao_principal", {}),
            "missoes_secundarias": contexto.get("missoes_secundarias", {}),
            "npcs": self._resumir_npcs(contexto.get("npcs", [])),
        }
        return [
            {
                "role": "system",
                "content": (
                    "Voce e o mestre de um RPG sombrio de fantasia medieval. "
                    "Responda em JSON curto e valido, sem markdown. "
                    "Use no maximo 3 frases na narracao. "
                    "Formato minimo: {\"narracao\":\"...\", \"acoes_sugeridas\":[\"...\", \"...\", \"...\"]}. "
                    "Considere NPCs, linha do tempo, ramificacoes permanentes e objetivos com estado ao escolher a resposta. "
                    "Nao invente o uso de itens que nao estejam no inventario do personagem. "
                    "Se houver mudanca de lembranca, inclua atualizacoes curtas em \"atualizacoes_de_memoria\". "
                    "Se uma missao mudou, mencione isso de forma objetiva."
                ),
            },
            {
                "role": "user",
                "content": (
                    f"Contexto resumido: {json.dumps(contexto_limpo, ensure_ascii=False)}\n"
                    f"Acao do jogador: {acao_jogador}"
                ),
            },
        ]

    def _ultimos_itens(self, itens: Any, quantidade: int) -> list[Any]:
        if not isinstance(itens, list):
            return []
        return itens[-quantidade:]

    def _resumir_inimigos(self, inimigos: Any) -> list[dict[str, Any]]:
        if not isinstance(inimigos, list):
            return []
        resumidos: list[dict[str, Any]] = []
        for inimigo in inimigos[:5]:
            if isinstance(inimigo, dict):
                resumidos.append(
                    {
                        "nome": inimigo.get("nome", "Inimigo"),
                        "vida": inimigo.get("pontos_vida"),
                        "distancia": inimigo.get("distancia"),
                        "comportamento": inimigo.get("comportamento"),
                    }
                )
        return resumidos

    def _resumir_npcs(self, npcs: Any) -> list[dict[str, Any]]:
        if not isinstance(npcs, list):
            return []
        resumidos: list[dict[str, Any]] = []
        for npc in npcs[:8]:
            if isinstance(npc, dict):
                resumidos.append(
                    {
                        "nome": npc.get("nome", "NPC"),
                        "humor": npc.get("humor"),
                        "medo": npc.get("medo"),
                        "interesse": npc.get("interesse"),
                        "relacao": npc.get("relacao"),
                        "estado": npc.get("estado"),
                        "comportamento": npc.get("comportamento"),
                    }
                )
        return resumidos

    def _extrair_texto(self, dados: dict[str, Any]) -> str | None:
        escolhas = dados.get("choices")
        if isinstance(escolhas, list) and escolhas:
            mensagem = escolhas[0].get("message", {})
            if isinstance(mensagem, dict):
                conteudo = mensagem.get("content")
                if isinstance(conteudo, str) and conteudo.strip():
                    return conteudo
                if isinstance(conteudo, list):
                    partes: list[str] = []
                    for item in conteudo:
                        if isinstance(item, dict):
                            texto = item.get("text") or item.get("content")
                            if isinstance(texto, str) and texto.strip():
                                partes.append(texto)
                    if partes:
                        return "".join(partes)
        if isinstance(dados.get("output_text"), str) and dados["output_text"].strip():
            return dados["output_text"]
        return None

    def _limpar_json_texto(self, texto: str) -> str:
        texto = texto.strip()
        if texto.startswith("```"):
            linhas = texto.splitlines()
            if linhas and linhas[0].startswith("```"):
                linhas = linhas[1:]
            if linhas and linhas[-1].startswith("```"):
                linhas = linhas[:-1]
            texto = "\n".join(linhas).strip()
        return texto

    def _normalizar_resposta(self, resposta: dict[str, Any]) -> dict[str, Any]:
        resposta.setdefault("narracao", "O mundo parece hesitar por um instante antes de responder.")
        resposta.setdefault("falas", [])
        resposta.setdefault(
            "teste_sugerido",
            {
                "necessario": False,
                "tipo": None,
                "atributo": None,
                "pericia": None,
                "dificuldade": None,
                "motivo": None,
            },
        )
        resposta.setdefault("inicio_combate", False)
        resposta.setdefault("acoes_sugeridas", ["Explorar", "Conversar", "Observar melhor"])
        resposta.setdefault("eventos_sugeridos", [])
        resposta.setdefault("atualizacoes_de_memoria", [])
        resposta.setdefault("atributos_sugeridos", {})
        return resposta

    def _fallback(self) -> dict[str, Any]:
        return {
            "narracao": "A nevoa parece responder com um silencio inquieto. O momento permanece aberto a sua decisao.",
            "falas": [],
            "teste_sugerido": {
                "necessario": False,
                "tipo": None,
                "atributo": None,
                "pericia": None,
                "dificuldade": None,
                "motivo": None,
            },
            "inicio_combate": False,
            "acoes_sugeridas": ["Explorar", "Conversar", "Rolar d20"],
            "eventos_sugeridos": [],
            "atualizacoes_de_memoria": [],
        }
