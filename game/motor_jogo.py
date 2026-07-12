from __future__ import annotations

from typing import Any

from ai.mestre_falso import FakeGameMaster
from ai.mestre_api import ApiGameMaster
from app.configuracao import carregar_configuracao_app
from game.dados import ItemInventario, Personagem
from game.regras import calcular_pericia, calcular_salvaguarda
from game.rolagem_dados import ResultadoRolagem, rolar_dado
from persistence.banco import BancoSQLite


class MotorJogo:
    def __init__(self, banco: BancoSQLite) -> None:
        self.banco = banco
        self.mestre = FakeGameMaster()
        self.personagem = Personagem()
        self.campanha_id: int | None = None
        self.narrativa: list[str] = []
        self.historico_combate: list[str] = []
        self.historico_mundo: list[str] = []
        self.linha_tempo: list[dict[str, Any]] = []
        self.resumo_sessao: list[str] = []
        self.combate_ativo = False
        self.status_combate = "nenhum"
        self.ordem_turnos: list[str] = []
        self.turno_atual = 0
        self.rodada_atual = 1
        self.inimigos_ativos: list[dict[str, Any]] = []
        self.total_inimigos_no_encontro = 0
        self.memoria_persistente: list[str] = []
        self.estado_personagem_combate: list[str] = []
        self.diario_sessoes: list[dict[str, Any]] = []
        self.sessao_diario_ativa: str = "sessao_1"
        self.ramificacoes_historia: list[str] = []
        self.npcs: list[dict[str, Any]] = self._criar_npcs_iniciais()
        self.missao_principal = self._normalizar_missao(self._criar_missao_principal())
        self.missoes_secundarias = self._normalizar_missoes_secundarias(self._criar_missoes_secundarias())
        self.ultimo_resultado_teste: dict[str, Any] | None = None
        self.ultima_resposta_ia: dict[str, Any] = {}
        self.vantagem_proxima_rolagem = False
        self.desvantagem_proxima_rolagem = False
        self._carregar_ou_criar_campanha_inicial()
        self._configurar_mestre()

    def _configurar_mestre(self) -> None:
        configuracao = carregar_configuracao_app()
        if configuracao.provedor_ia.lower() == "openai" and configuracao.chave_api_ia:
            self.mestre = ApiGameMaster(
                chave_api=configuracao.chave_api_ia,
                url_api=configuracao.url_api_ia,
                modelo=configuracao.modelo_ia,
                temperatura=configuracao.temperatura_ia,
                limite_contexto=configuracao.limite_contexto,
            )
        else:
            self.mestre = FakeGameMaster()

    def _estado_atual(self) -> dict[str, Any]:
        return {
            "narrativa": self.narrativa,
            "historico_combate": self.historico_combate,
            "historico_mundo": self.historico_mundo,
            "linha_tempo": self.linha_tempo,
            "resumo_sessao": self.resumo_sessao[-20:],
            "memoria_persistente": self.memoria_persistente,
            "ramificacoes_resumo": self.resumo_ramificacoes(),
            "npcs": self.npcs,
            "diario_sessoes": self.diario_sessoes,
            "sessao_diario_ativa": self.sessao_diario_ativa,
            "ramificacoes_historia": self.ramificacoes_historia,
            "combate_ativo": self.combate_ativo,
            "status_combate": self.status_combate,
            "ordem_turnos": self.ordem_turnos,
            "turno_atual": self.turno_atual,
            "rodada_atual": self.rodada_atual,
            "inimigos_ativos": self.inimigos_ativos,
            "total_inimigos_no_encontro": self.total_inimigos_no_encontro,
            "estado_personagem_combate": self.estado_personagem_combate,
            "missao_principal": self.missao_principal,
            "missoes_secundarias": self.missoes_secundarias,
            "inventario": [item.nome for item in self.personagem.inventario],
            "moeda_ouro": self.personagem.moeda_ouro,
            "ultimo_resultado_teste": self.ultimo_resultado_teste,
            "vantagem_proxima_rolagem": self.vantagem_proxima_rolagem,
            "desvantagem_proxima_rolagem": self.desvantagem_proxima_rolagem,
        }

    def _criar_missao_principal(self) -> dict[str, Any]:
        return {
            "id": "principal_valedouro",
            "titulo": "Investigar o desaparecimento na Névoa de Valedouro",
            "descricao": "Entender a origem da névoa, das vozes e do sino que toca sozinho.",
            "status": "em_andamento",
            "etapa": "Chegada à vila",
            "objetivos": [
                {"id": "ouvir_taverna", "texto": "Investigar a taverna", "status": "nao_iniciada"},
                {"id": "reunir_provas", "texto": "Reunir provas", "status": "nao_iniciada"},
                {"id": "capela", "texto": "Descobrir o que acontece na capela", "status": "nao_iniciada"},
            ],
            "recompensa": "Experiência, tesouro e avanço da história",
        }

    def _criar_npcs_iniciais(self) -> list[dict[str, Any]]:
        return [
            {
                "id": "taverneira_brasa",
                "nome": "Taverneira da Brasa Baixa",
                "papel": "dona da taverna",
                "humor": "cautelosa",
                "medo": "a capela e a neblina",
                "interesse": "proteger os clientes",
                "relacao": 1,
                "estado": "observando",
                "ultima_interacao": "Acolheu o aventureiro na chegada.",
            },
            {
                "id": "ferreiro_valedouro",
                "nome": "Ferreiro de Valedouro",
                "papel": "artesão e conselheiro",
                "humor": "fechado",
                "medo": "marcas antigas",
                "interesse": "entender a origem do símbolo",
                "relacao": 0,
                "estado": "aguardando_provas",
                "ultima_interacao": "Ainda não recebeu provas do aventureiro.",
            },
            {
                "id": "menina_sinos",
                "nome": "Menina dos Sinos",
                "papel": "testemunha local",
                "humor": "assustada",
                "medo": "sombras na rua",
                "interesse": "contar o que ouviu",
                "relacao": 0,
                "estado": "silenciosa",
                "ultima_interacao": "Diz ouvir o sino quando ninguém mais ouve.",
            },
        ]

    def _normalizar_objetivos_missao(self, objetivos: Any) -> list[dict[str, Any]]:
        if not isinstance(objetivos, list):
            return []
        normalizados: list[dict[str, Any]] = []
        for indice, objetivo in enumerate(objetivos, start=1):
            if isinstance(objetivo, str):
                normalizados.append(
                    {
                        "id": f"objetivo_{indice}",
                        "texto": objetivo,
                        "status": "nao_iniciada",
                    }
                )
            elif isinstance(objetivo, dict):
                normalizados.append(
                    {
                        "id": objetivo.get("id", f"objetivo_{indice}"),
                        "texto": objetivo.get("texto", objetivo.get("descricao", f"Objetivo {indice}")),
                        "status": objetivo.get("status", "nao_iniciada"),
                    }
                )
        return normalizados

    def _normalizar_missao(self, missao: Any) -> dict[str, Any]:
        if not isinstance(missao, dict):
            missao = self._criar_missao_principal()
        missao["objetivos"] = self._normalizar_objetivos_missao(missao.get("objetivos", []))
        missao.setdefault("status", "em_andamento")
        missao.setdefault("etapa", "Chegada à vila")
        missao.setdefault("recompensa", "Experiência, tesouro e avanço da história")
        missao.setdefault("descricao", "Entender a origem da névoa, das vozes e do sino que toca sozinho.")
        return missao

    def _criar_missoes_secundarias(self) -> dict[str, dict[str, Any]]:
        return {
            "missa_ferreiro": {
                "id": "missa_ferreiro",
                "titulo": "Levar provas ao ferreiro",
                "descricao": "Entregar ao ferreiro os sinais encontrados na vila para que ele os reconheça.",
                "status": "nao_iniciada",
                "visivel": False,
                "etapa": "Aguardando provas",
                "objetivos": [
                    "Encontrar provas na vila",
                    "Entregar ao ferreiro",
                    "Ouvir o que ele reconhece",
                ],
                "recompensa": "Amuleto da Capela e experiência",
                "conclusao": "Você entrega as provas ao ferreiro. Ele as examina em silêncio e confirma que a marca é antiga.",
            },
            "missa_sino": {
                "id": "missa_sino",
                "titulo": "Descobrir a origem do sino",
                "descricao": "Seguir os sons da madrugada até a fonte do toque impossível.",
                "status": "nao_iniciada",
                "visivel": False,
                "etapa": "Sinos distantes",
                "objetivos": [
                    "Perguntar na vila",
                    "Seguir pistas",
                    "Investigar a capela",
                ],
                "recompensa": "Consequências narrativas e pistas sobre o horror",
                "conclusao": "O sino deixa de ser um rumor e se torna parte da trama.",
            },
        }

    def _normalizar_missoes_secundarias(self, missoes: Any) -> dict[str, dict[str, Any]]:
        if not isinstance(missoes, dict):
            return self._criar_missoes_secundarias()
        normalizadas: dict[str, dict[str, Any]] = {}
        for missao_id, dados in missoes.items():
            if not isinstance(dados, dict):
                continue
            copia = dict(dados)
            if "visivel" not in copia:
                copia["visivel"] = copia.get("status") not in {"nao_iniciada", "sem_estado"}
            normalizadas[str(missao_id)] = copia
        if not normalizadas:
            return self._criar_missoes_secundarias()
        return normalizadas

    def _carregar_memoria_padrao(self) -> None:
        if not self.memoria_persistente:
            self.memoria_persistente = [
                "O personagem chegou a Valedouro durante uma tempestade.",
                "Há rumores de uma capela abandonada e de um sino que toca sozinho.",
            ]

    def _resumir_missao_principal(self) -> str:
        missao = self.missao_principal if isinstance(self.missao_principal, dict) else {}
        titulo = missao.get("titulo", "Sem missão")
        status = missao.get("status", "sem estado")
        etapa = missao.get("etapa", "")
        if etapa:
            return f"{titulo} - {status} ({etapa})"
        return f"{titulo} - {status}"

    def _texto_missoes_secundarias(self) -> list[str]:
        linhas: list[str] = []
        for dados in self.missoes_secundarias.values():
            if not isinstance(dados, dict):
                continue
            if not bool(dados.get("visivel", False)):
                continue
            titulo = dados.get("titulo", "Missão")
            status = dados.get("status", "sem estado")
            etapa = dados.get("etapa", "")
            if etapa:
                linhas.append(f"{titulo} - {status} ({etapa})")
            else:
                linhas.append(f"{titulo} - {status}")
        return linhas

    def resumo_missoes_secundarias_para_jogador(self) -> str:
        linhas = self._texto_missoes_secundarias()
        if not linhas:
            return "Ainda não há missões secundárias descobertas."
        return "\n".join(linhas)

    def _obter_sessao_diario_ativa(self) -> dict[str, Any]:
        for sessao in self.diario_sessoes:
            if isinstance(sessao, dict) and sessao.get("id") == self.sessao_diario_ativa:
                return sessao
        sessao = {
            "id": self.sessao_diario_ativa,
            "titulo": f"Sessão {len(self.diario_sessoes) + 1}",
            "entradas": [],
        }
        self.diario_sessoes.append(sessao)
        return sessao

    def iniciar_nova_sessao_diario(self, titulo: str | None = None) -> str:
        novo_id = f"sessao_{len(self.diario_sessoes) + 1}"
        sessao = {
            "id": novo_id,
            "titulo": titulo or f"Sessão {len(self.diario_sessoes) + 1}",
            "entradas": [],
        }
        self.diario_sessoes.append(sessao)
        self.sessao_diario_ativa = novo_id
        return novo_id

    def obter_entradas_diario(
        self,
        sessao_id: str | None = None,
        missao_id: str | None = None,
        npc_id: str | None = None,
    ) -> list[dict[str, Any]]:
        sessoes = self.diario_sessoes
        if sessao_id:
            sessoes = [sessao for sessao in sessoes if isinstance(sessao, dict) and sessao.get("id") == sessao_id]
        entradas: list[dict[str, Any]] = []
        for sessao in sessoes:
            if not isinstance(sessao, dict):
                continue
            for entrada in sessao.get("entradas", []):
                if not isinstance(entrada, dict):
                    continue
                if missao_id and entrada.get("missao_id") != missao_id:
                    continue
                if npc_id and entrada.get("npc_id") != npc_id:
                    continue
                entradas.append(entrada)
        return entradas

    def resumo_sessoes_diario(self) -> list[dict[str, Any]]:
        resumos: list[dict[str, Any]] = []
        for indice, sessao in enumerate(self.diario_sessoes, start=1):
            if not isinstance(sessao, dict):
                continue
            entradas = sessao.get("entradas", [])
            entradas_validas = entradas if isinstance(entradas, list) else []
            missao_eventos = 0
            npc_eventos = 0
            bifurcacoes = 0
            for entrada in entradas_validas:
                if not isinstance(entrada, dict):
                    continue
                if entrada.get("eh_missao"):
                    missao_eventos += 1
                if entrada.get("eh_npc_importante"):
                    npc_eventos += 1
                if entrada.get("destaque") or entrada.get("tipo") == "ramificacao":
                    bifurcacoes += 1
            ultima_entrada = ""
            if entradas_validas:
                ultima = entradas_validas[-1]
                if isinstance(ultima, dict):
                    ultima_entrada = str(ultima.get("texto", ""))
            resumos.append(
                {
                    "indice": indice,
                    "id": sessao.get("id", f"sessao_{indice}"),
                    "titulo": sessao.get("titulo", f"Sessão {indice}"),
                    "entradas": len(entradas_validas),
                    "eventos_missao": missao_eventos,
                    "eventos_npc": npc_eventos,
                    "bifurcacoes": bifurcacoes,
                    "ultima_entrada": ultima_entrada,
                }
            )
        return resumos

    def _npc_importante(self, npc: dict[str, Any] | None) -> bool:
        if not isinstance(npc, dict):
            return False
        comportamento = str(npc.get("comportamento", "")).lower()
        relacao = int(npc.get("relacao", 0))
        return comportamento in {"aliado", "hostil"} or relacao >= 2 or relacao <= -2

    def _classificar_evento_diario(
        self,
        tipo: str,
        texto: str,
        impacto: str,
        npc_id: str | None,
        missao_id: str | None,
    ) -> dict[str, Any]:
        tipo_limpo = tipo.strip().lower()
        npc = self._encontrar_npc(npc_id) if npc_id else None
        missao_principal_id = self.missao_principal.get("id")
        eh_missao = tipo_limpo in {"missao_principal", "missao_secundaria", "objetivo"}
        eh_npc_importante = self._npc_importante(npc)
        eh_bifurcacao = tipo_limpo == "ramificacao"
        destaque = eh_missao or eh_npc_importante or eh_bifurcacao
        if eh_bifurcacao:
            etiqueta = "Bifurcação"
        elif eh_missao:
            etiqueta = "Missão"
        elif eh_npc_importante:
            etiqueta = f"NPC importante: {npc.get('nome', 'NPC')}" if isinstance(npc, dict) else "NPC importante"
        elif tipo_limpo == "npc":
            etiqueta = "NPC"
        elif tipo_limpo == "teste":
            etiqueta = "Teste"
        elif tipo_limpo == "combate":
            etiqueta = "Combate"
        else:
            etiqueta = "Narrativa"
        return {
            "destaque": destaque,
            "etiqueta": etiqueta,
            "npc_nome": npc.get("nome") if isinstance(npc, dict) else None,
            "missao_principal": missao_id == missao_principal_id,
            "eh_npc_importante": eh_npc_importante,
            "eh_missao": eh_missao,
            "eh_bifurcacao": eh_bifurcacao,
        }

    def _registrar_linha_tempo(
        self,
        tipo: str,
        texto: str,
        impacto: str = "",
        npc_id: str | None = None,
        missao_id: str | None = None,
    ) -> None:
        texto_limpo = texto.strip()
        if not texto_limpo:
            return
        sessao = self._obter_sessao_diario_ativa()
        missao_id_normalizado = missao_id or self.missao_principal.get("id")
        classificacao = self._classificar_evento_diario(tipo, texto_limpo, impacto, npc_id, missao_id_normalizado)
        self.linha_tempo.append(
            {
                "tipo": tipo,
                "texto": texto_limpo,
                "impacto": impacto.strip(),
                "npc_id": npc_id,
                "missao_id": missao_id_normalizado,
                "sessao_id": sessao["id"],
                "rodada": self.rodada_atual,
                "turno": self.turno_em_andamento(),
                **classificacao,
            }
        )
        sessao.setdefault("entradas", []).append(
            {
                "tipo": tipo,
                "texto": texto_limpo,
                "impacto": impacto.strip(),
                "npc_id": npc_id,
                "missao_id": missao_id_normalizado,
                "rodada": self.rodada_atual,
                "turno": self.turno_em_andamento(),
                **classificacao,
            }
        )
        self.resumo_sessao.append(texto_limpo)
        self.linha_tempo = self.linha_tempo[-80:]
        self.resumo_sessao = self.resumo_sessao[-20:]

    def _adicionar_estado_personagem(self, estado: str) -> None:
        estado_limpo = estado.strip().lower()
        if not estado_limpo:
            return
        if estado_limpo not in self.estado_personagem_combate:
            self.estado_personagem_combate.append(estado_limpo)

    def _remover_estado_personagem(self, estado: str) -> None:
        estado_limpo = estado.strip().lower()
        self.estado_personagem_combate = [item for item in self.estado_personagem_combate if item != estado_limpo]

    def resumo_estados_personagem(self) -> str:
        if not self.estado_personagem_combate:
            return "Sem estados de combate ativos."
        return "Estados ativos: " + ", ".join(self.estado_personagem_combate)

    def _registrar_ramificacao(self, codigo: str, texto: str) -> None:
        codigo_limpo = codigo.strip().lower()
        if not codigo_limpo:
            return
        if codigo_limpo not in self.ramificacoes_historia:
            self.ramificacoes_historia.append(codigo_limpo)
            self.historico_mundo.append(texto)
            self._registrar_linha_tempo("ramificacao", texto, "Mudança permanente")

    def _detalhes_ramificacoes_historia(self) -> list[dict[str, str]]:
        mapa = {
            "taverneira_confiou": {
                "titulo": "Taverneira confiante",
                "descricao": "A taverneira passou a reconhecer o aventureiro como alguém digno de ouvir rumores e receber apoio.",
            },
            "ferreiro_aliado": {
                "titulo": "Ferreiro aliado",
                "descricao": "O ferreiro passa a tratar o personagem como aliado e muda o tom das conversas futuras.",
            },
            "missao_ferreiro_concluida": {
                "titulo": "Missão secundária resolvida",
                "descricao": "Levar provas ao ferreiro deixou de ser apenas um evento e virou um ponto fixo da história.",
            },
            "combate_na_capela": {
                "titulo": "Combate na capela",
                "descricao": "A investigação avançou até um confronto direto, alterando o rumo da campanha.",
            },
            "entrada_taverna": {
                "titulo": "Entrada na taverna",
                "descricao": "A conversa inicial na taverna abriu a primeira trilha social da campanha.",
            },
            "pista_sinos": {
                "titulo": "Pista dos sinos",
                "descricao": "A menina dos sinos revelou uma pista persistente sobre a capela e a neblina.",
            },
        }
        return [
            {"codigo": codigo, **mapa.get(codigo, {"titulo": codigo, "descricao": "Consequência permanente registrada na campanha."})}
            for codigo in self.ramificacoes_historia
        ]

    def resumo_ramificacoes(self) -> str:
        detalhes = self._detalhes_ramificacoes_historia()
        if not detalhes:
            return "Nenhuma bifurcação permanente registrada ainda."
        return "\n".join(f"- {item['titulo']}: {item['descricao']}" for item in detalhes)

    def _registrar_memoria_acao(self, texto: str) -> None:
        texto_limpo = texto.strip()
        if not texto_limpo:
            return
        if texto_limpo not in self.memoria_persistente:
            self.memoria_persistente.append(texto_limpo)
        self.memoria_persistente = self.memoria_persistente[-25:]

    def _aplicar_atualizacoes_memoria(self, atualizacoes: Any) -> None:
        if not isinstance(atualizacoes, list):
            return
        for item in atualizacoes:
            if isinstance(item, str):
                self._registrar_memoria_acao(item)
            elif isinstance(item, dict):
                texto = item.get("texto") or item.get("descricao") or item.get("memoria")
                if isinstance(texto, str):
                    self._registrar_memoria_acao(texto)

    def _marcar_missao_secundaria(
        self,
        missao_id: str,
        status: str,
        etapa: str | None = None,
        memoria: str | None = None,
    ) -> None:
        missao = self.missoes_secundarias.get(missao_id)
        if missao is None:
            return
        missao["status"] = status
        if etapa is not None:
            missao["etapa"] = etapa
        if memoria:
            self._registrar_memoria_acao(memoria)
        texto_evento = f"{missao.get('titulo', missao_id)} - {status}"
        if etapa:
            texto_evento = f"{texto_evento} ({etapa})"
        self._registrar_linha_tempo("missao_secundaria", texto_evento, status, missao_id=missao_id)

    def _revelar_missao_secundaria(self, missao_id: str, etapa: str | None = None) -> None:
        missao = self.missoes_secundarias.get(missao_id)
        if not isinstance(missao, dict):
            return
        missao["visivel"] = True
        if etapa is not None and not missao.get("etapa"):
            missao["etapa"] = etapa

    def _concluir_missao_principal(self, etapa: str, memoria: str | None = None) -> None:
        self.missao_principal["status"] = "concluida"
        self.missao_principal["etapa"] = etapa
        if memoria:
            self._registrar_memoria_acao(memoria)
        self._registrar_linha_tempo("missao_principal", etapa, "Concluída")

    def _progresso_missao(self, objetivo_id: str, status: str, impacto: str = "") -> None:
        objetivos = self.missao_principal.get("objetivos", [])
        if not isinstance(objetivos, list):
            return
        for objetivo in objetivos:
            if isinstance(objetivo, dict) and objetivo.get("id") == objetivo_id:
                objetivo["status"] = status
                if impacto:
                    self._registrar_linha_tempo("objetivo", objetivo.get("texto", objetivo_id), impacto)
                break

    def _encontrar_npc(self, termo: str) -> dict[str, Any] | None:
        termo_normalizado = termo.strip().lower()
        for npc in self.npcs:
            if termo_normalizado in {str(npc.get("id", "")).lower(), str(npc.get("nome", "")).lower()}:
                return npc
        for npc in self.npcs:
            if termo_normalizado and termo_normalizado in str(npc.get("nome", "")).lower():
                return npc
        return None

    def _ajustar_relacao_npc(self, npc: dict[str, Any], delta: int, humor: str | None = None, estado: str | None = None) -> None:
        npc["relacao"] = max(-5, min(5, int(npc.get("relacao", 0)) + delta))
        if humor is not None:
            npc["humor"] = humor
        if estado is not None:
            npc["estado"] = estado
        relacao = int(npc.get("relacao", 0))
        if relacao >= 3:
            npc["comportamento"] = "aliado"
        elif relacao <= -3:
            npc["comportamento"] = "hostil"
        elif relacao <= 0:
            npc["comportamento"] = "desconfiado"
        else:
            npc["comportamento"] = "observador"

    def _processar_npcs_por_acao(self, acao_jogador: str, resposta: dict[str, Any]) -> None:
        acao = acao_jogador.lower()
        ferreiro_aliado = "ferreiro_aliado" in self.ramificacoes_historia
        taverneira_confiou = "taverneira_confiou" in self.ramificacoes_historia
        if any(palavra in acao for palavra in ("taverna", "taberna", "brasa")):
            npc = self._encontrar_npc("taverneira_brasa")
            if npc:
                delta = 2 if taverneira_confiou else (1 if "gentil" in acao or "ajudar" in acao else 0)
                self._ajustar_relacao_npc(npc, delta, humor="observadora", estado="conversando")
                npc["ultima_interacao"] = (
                    "Falou sobre rumores da noite e passou a confiar mais no aventureiro."
                    if delta > 0
                    else "Falou sobre rumores da noite e observou o aventureiro com atenção."
                )
                self._registrar_linha_tempo("npc", "A taverneira reagiu aos rumores citados.", "Conversa", npc["id"])
                self._registrar_ramificacao("entrada_taverna", "A conversa na taverna abriu um ramo social permanente na campanha.")
                self._revelar_missao_secundaria("missa_ferreiro", "Aguardando provas")
                self._revelar_missao_secundaria("missa_sino", "Sinos distantes")
                if delta > 0:
                    self._registrar_ramificacao("taverneira_confiou", "A taverneira passou a confiar mais no aventureiro.")
        if "ferreiro" in acao:
            npc = self._encontrar_npc("ferreiro_valedouro")
            if npc:
                if any(palavra in acao for palavra in ("entregar", "mostrar", "levar", "dar")):
                    self._ajustar_relacao_npc(npc, 3 if ferreiro_aliado else 2, humor="atento", estado="recebendo_provas")
                    npc["ultima_interacao"] = "Recebeu as provas e reconheceu algo antigo."
                    self._registrar_linha_tempo("npc", "O ferreiro recebeu as provas.", "Avanço de missão", npc["id"], "missa_ferreiro")
                    self._revelar_missao_secundaria("missa_ferreiro", "Pronta para entrega")
                    self._progresso_missao("reunir_provas", "concluida", "Provas entregues ao ferreiro.")
                    self._progresso_missao("capela", "em_andamento", "Nova pista aponta para a capela.")
                    self._registrar_ramificacao("ferreiro_aliado", "O ferreiro virou aliado e apontou o caminho da capela.")
                else:
                    self._ajustar_relacao_npc(npc, 1 if ferreiro_aliado else 0, humor="fechado", estado="escutando")
                    if ferreiro_aliado:
                        npc["ultima_interacao"] = "O ferreiro o trata como alguém em quem pode confiar."
        if "sino" in acao or "capela" in acao:
            npc = self._encontrar_npc("menina_sinos")
            if npc:
                delta = 2 if "acalmar" in acao else 1
                self._ajustar_relacao_npc(npc, delta, humor="assustada", estado="falando_baixo")
                npc["ultima_interacao"] = "Confessou que o sino toca quando a névoa fica mais densa."
                self._registrar_linha_tempo("npc", "A menina dos sinos reagiu ao nome da capela.", "Pista", npc["id"])
                self._revelar_missao_secundaria("missa_sino", "Sinos distantes")
                self._registrar_ramificacao("pista_sinos", "A pista dos sinos se tornou uma consequência permanente da investigação.")
        if resposta.get("inicio_combate"):
            self._registrar_ramificacao("combate_na_capela", "A investigação levou ao combate na capela.")

    def _atualizar_missoes_por_acao(self, acao_jogador: str, resposta: dict[str, Any]) -> None:
        acao = acao_jogador.lower()
        if any(palavra in acao for palavra in ("taverna", "taberna", "bar", "ferreiro")):
            self.missao_principal["etapa"] = "Coletando rumores na vila"
            self.missao_principal["status"] = "em_andamento"
            self._registrar_memoria_acao("O aventureiro reuniu novos rumores em Valedouro.")
            self._progresso_missao("ouvir_taverna", "em_andamento", "Rumores coletados na taverna.")
            self._revelar_missao_secundaria("missa_ferreiro", "Aguardando provas")
        if any(palavra in acao for palavra in ("prova", "relato", "documento", "amuleto")):
            self._marcar_missao_secundaria(
                "missa_ferreiro",
                "em_andamento",
                "Pronta para entrega",
                "Há provas suficientes para levar ao ferreiro.",
            )
            self._revelar_missao_secundaria("missa_ferreiro", "Pronta para entrega")
            self._progresso_missao("reunir_provas", "em_andamento", "Provas quase reunidas.")
        if "ferreiro" in acao and any(palavra in acao for palavra in ("entregar", "levar", "mostrar", "dar")):
            self._marcar_missao_secundaria(
                "missa_ferreiro",
                "concluida",
                "Concluída",
                "Você levou as provas ao ferreiro e a missão secundária foi concluída.",
            )
            self.missao_principal["etapa"] = "O ferreiro apontou a capela"
            self._progresso_missao("reunir_provas", "concluida", "Provas entregues ao ferreiro.")
            self._registrar_ramificacao("missao_ferreiro_concluida", "A missão de levar provas ao ferreiro foi concluída.")
        if "capela" in acao:
            self.missao_principal["etapa"] = "Investigando a capela"
            self.missao_principal["status"] = "em_andamento"
            self._progresso_missao("capela", "em_andamento", "Investigações se aproximam da capela.")
            self._revelar_missao_secundaria("missa_sino", "Sinos distantes")
        if resposta.get("inicio_combate"):
            self.missao_principal["etapa"] = "Ameaça descoberta"
            self._registrar_memoria_acao("Um combate começou como consequência direta da investigação.")
            self._registrar_ramificacao("combate_descoberto", "A investigação revelou um combate inevitável e mudou a rota da campanha.")
        eventos = resposta.get("eventos_sugeridos", [])
        if isinstance(eventos, list):
            for evento in eventos:
                if isinstance(evento, dict) and evento.get("tipo") == "missao_concluida":
                    missao_id = evento.get("missao_id")
                    if isinstance(missao_id, str):
                        self._marcar_missao_secundaria(
                            missao_id,
                            "concluida",
                            evento.get("etapa") if isinstance(evento.get("etapa"), str) else None,
                            evento.get("memoria") if isinstance(evento.get("memoria"), str) else None,
                        )
        if isinstance(resposta.get("eventos_sugeridos"), list):
            for evento in resposta["eventos_sugeridos"]:
                if isinstance(evento, dict) and evento.get("tipo") == "missao_principal_concluida":
                    etapa = evento.get("etapa") if isinstance(evento.get("etapa"), str) else "A ameaça de Valedouro foi resolvida"
                    memoria = evento.get("memoria") if isinstance(evento.get("memoria"), str) else None
                    self._concluir_missao_principal(etapa, memoria)
        self.memoria_persistente = self.memoria_persistente[-25:]

    def _carregar_ou_criar_campanha_inicial(self) -> None:
        campanhas = self.banco.listar_campanhas()
        if campanhas:
            campanha = campanhas[0]
            self.campanha_id = campanha["id"]
            self.personagem = Personagem.de_dict(campanha["personagem"])
            estado = campanha["estado"]
            self.narrativa = estado.get("narrativa", [])
            self.historico_combate = estado.get("historico_combate", [])
            self.historico_mundo = estado.get("historico_mundo", [])
            linha_tempo = estado.get("linha_tempo", [])
            self.linha_tempo = linha_tempo if isinstance(linha_tempo, list) else []
            resumo_sessao = estado.get("resumo_sessao", [])
            self.resumo_sessao = resumo_sessao if isinstance(resumo_sessao, list) else []
            self.combate_ativo = estado.get("combate_ativo", False)
            self.status_combate = estado.get("status_combate", "nenhum")
            self.ordem_turnos = estado.get("ordem_turnos", [])
            self.turno_atual = estado.get("turno_atual", 0)
            self.rodada_atual = estado.get("rodada_atual", 1)
            self.inimigos_ativos = estado.get("inimigos_ativos", [])
            self.total_inimigos_no_encontro = estado.get("total_inimigos_no_encontro", len(self.inimigos_ativos))
            missao_principal = estado.get("missao_principal", self._criar_missao_principal())
            if isinstance(missao_principal, str):
                missao_principal = self._criar_missao_principal()
            self.missao_principal = self._normalizar_missao(missao_principal)
            missoes_secundarias = estado.get("missoes_secundarias", self._criar_missoes_secundarias())
            if not isinstance(missoes_secundarias, dict):
                missoes_secundarias = self._criar_missoes_secundarias()
            self.missoes_secundarias = self._normalizar_missoes_secundarias(missoes_secundarias)
            npcs = estado.get("npcs", self._criar_npcs_iniciais())
            if isinstance(npcs, list):
                self.npcs = npcs
            else:
                self.npcs = self._criar_npcs_iniciais()
            diario_sessoes = estado.get("diario_sessoes", [])
            self.diario_sessoes = diario_sessoes if isinstance(diario_sessoes, list) else []
            self.sessao_diario_ativa = estado.get("sessao_diario_ativa", "sessao_1")
            if self.diario_sessoes and not any(
                isinstance(sessao, dict) and sessao.get("id") == self.sessao_diario_ativa
                for sessao in self.diario_sessoes
            ):
                ultima_sessao = self.diario_sessoes[-1]
                if isinstance(ultima_sessao, dict) and isinstance(ultima_sessao.get("id"), str):
                    self.sessao_diario_ativa = ultima_sessao["id"]
            ramificacoes_historia = estado.get("ramificacoes_historia", [])
            self.ramificacoes_historia = ramificacoes_historia if isinstance(ramificacoes_historia, list) else []
            memoria_persistente = estado.get("memoria_persistente", [])
            if isinstance(memoria_persistente, list):
                self.memoria_persistente = memoria_persistente
            elif isinstance(memoria_persistente, str) and memoria_persistente.strip():
                self.memoria_persistente = [memoria_persistente.strip()]
            else:
                self.memoria_persistente = []
            self._carregar_memoria_padrao()
            estados_personagem = estado.get("estado_personagem_combate", [])
            self.estado_personagem_combate = estados_personagem if isinstance(estados_personagem, list) else []
            self.ultimo_resultado_teste = estado.get("ultimo_resultado_teste")
            self.vantagem_proxima_rolagem = estado.get("vantagem_proxima_rolagem", False)
            self.desvantagem_proxima_rolagem = estado.get("desvantagem_proxima_rolagem", False)
            return
        self.narrativa = [
            "A tempestade cobre Valedouro quando você chega à vila.",
            "Rumores falam de uma capela abandonada e de um sino que toca sozinho na madrugada.",
        ]
        self.historico_mundo = [
            "Campanha iniciada em Valedouro.",
            "A chuva acompanha a chegada do personagem.",
        ]
        self.linha_tempo = [
            {"tipo": "inicio", "texto": "A campanha começou em Valedouro.", "impacto": "Início", "npc_id": None, "rodada": 1, "turno": "nenhum"}
        ]
        self.resumo_sessao = ["Sessão iniciada em Valedouro."]
        self.diario_sessoes = []
        self.sessao_diario_ativa = "sessao_1"
        self.ramificacoes_historia = []
        self._carregar_memoria_padrao()
        self.personagem.moeda_ouro = max(self.personagem.moeda_ouro, 12)
        self.memoria_persistente.append("O aventureiro acabou de chegar à Taverna da Brasa Baixa.")
        self.salvar()

    def salvar(self) -> None:
        personagem_dict = self.personagem.para_dict()
        estado = self._estado_atual()
        if self.campanha_id is None:
            self.campanha_id = self.banco.salvar_campanha("A Névoa de Valedouro", personagem_dict, estado)
        else:
            self.banco.atualizar_campanha(self.campanha_id, personagem_dict, estado)

    def _inventario_em_texto(self) -> list[str]:
        return [item.nome.lower() for item in self.personagem.inventario if getattr(item, "nome", "").strip()]

    def _validar_item_na_acao(self, acao_jogador: str) -> str | None:
        acao = acao_jogador.lower()
        itens_inventario = self._inventario_em_texto()
        gatilhos_item = {
            "bomba": "bomba",
            "dinamite": "dinamite",
            "granada": "granada",
            "explosivo": "explosivo",
            "explosivos": "explosivos",
        }
        for termo, nome_legivel in gatilhos_item.items():
            if termo in acao and not any(termo in item for item in itens_inventario):
                return f"Você não possui {nome_legivel} no inventário."
        if any(termo in acao for termo in ("explod", "deton")):
            if not any(any(termo in item for termo in ("bomba", "dinamite", "granada", "explosivo")) for item in itens_inventario):
                return "Você não possui nenhum item explosivo no inventário."
        return None

    def processar_acao(self, acao_jogador: str) -> dict[str, Any]:
        self._registrar_memoria_acao(acao_jogador)
        self._registrar_linha_tempo("acao", acao_jogador, "Decisão do jogador")
        bloqueio_item = self._validar_item_na_acao(acao_jogador)
        if bloqueio_item is not None:
            narracao = f"{bloqueio_item} Tente usar algo que realmente esteja com você."
            self.narrativa.append(f"Jogador: {acao_jogador}")
            self.narrativa.append(f"Mestre: {narracao}")
            self.historico_mundo.append(f"Ação bloqueada: {bloqueio_item}")
            self._registrar_linha_tempo("acao", narracao, "Item ausente")
            resposta_bloqueada = {
                "narracao": narracao,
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
                "acoes_sugeridas": ["Observar", "Conversar", "Usar um item do inventário"],
                "eventos_sugeridos": [],
                "atualizacoes_de_memoria": [],
            }
            self.ultima_resposta_ia = resposta_bloqueada
            self.salvar()
            return resposta_bloqueada
        resposta = self.mestre.processar_acao(self._estado_atual(), acao_jogador)
        self.ultima_resposta_ia = resposta
        self._aplicar_atualizacoes_memoria(resposta.get("atualizacoes_de_memoria", []))
        self._atualizar_missoes_por_acao(acao_jogador, resposta)
        self._processar_npcs_por_acao(acao_jogador, resposta)
        narracao = resposta.get("narracao", "")
        if narracao:
            self.narrativa.append(f"Jogador: {acao_jogador}")
            self.narrativa.append(f"Mestre: {narracao}")
            self.historico_mundo.append(f"Ação: {acao_jogador}")
            self.historico_mundo.append(f"Resposta: {narracao}")
            self._registrar_linha_tempo("narrativa", narracao, "Resposta da IA")
        self.salvar()
        return resposta

    def resolver_acao_criativa(
        self,
        descricao: str,
        atributo: str | None = None,
        pericia: str | None = None,
        dificuldade: int | None = None,
        vantagem: bool = False,
        desvantagem: bool = False,
    ) -> dict[str, Any]:
        if pericia:
            resultado = self.rolar_pericia(pericia, dificuldade or 10, vantagem, desvantagem)
        elif atributo:
            resultado = self.rolar_salvaguarda(atributo, dificuldade or 10, vantagem, desvantagem)
        else:
            resultado = {"sucesso": None, "texto": descricao, "total": None}
        self.historico_combate.append(f"Ação criativa: {descricao}")
        self.historico_mundo.append(f"Ação criativa resolvida: {descricao}")
        if isinstance(resultado, dict):
            efeito = resultado.get("grau") or ("sucesso" if resultado.get("sucesso") else "falha")
            self._registrar_linha_tempo("teste", descricao, str(efeito))
        self._registrar_memoria_acao(descricao)
        self.salvar()
        return resultado

    def _consumir_modificadores_rolagem(self) -> tuple[bool, bool]:
        vantagem = self.vantagem_proxima_rolagem
        desvantagem = self.desvantagem_proxima_rolagem
        self.vantagem_proxima_rolagem = False
        self.desvantagem_proxima_rolagem = False
        return vantagem, desvantagem

    def rolar_pericia(self, pericia: str, dificuldade: int, vantagem: bool = False, desvantagem: bool = False) -> dict[str, Any]:
        if vantagem or desvantagem:
            # explicit modifiers supplied by caller
            pass
        else:
            vantagem, desvantagem = self._consumir_modificadores_rolagem()
        resultado = calcular_pericia(
            self.personagem.atributos,
            pericia.lower(),
            self.personagem.nivel,
            self.personagem.proficiencias,
            dificuldade,
            vantagem,
            desvantagem,
        )
        self.ultimo_resultado_teste = {
            "tipo": "pericia",
            "pericia": pericia,
            "resultado": resultado.__dict__,
        }
        self.historico_mundo.append(f"Teste de perícia: {resultado.texto} contra {dificuldade}.")
        self._registrar_linha_tempo("teste", f"Perícia {pericia}", resultado.grau)
        self._registrar_memoria_acao(f"Teste de perícia em {pericia}")
        self.salvar()
        return {
            "sucesso": resultado.sucesso,
            "texto": resultado.texto,
            "total": resultado.total,
            "grau": resultado.grau,
            "margem": resultado.margem,
            "efeito_narrativo": resultado.efeito_narrativo,
        }

    def rolar_salvaguarda(self, atributo: str, dificuldade: int, vantagem: bool = False, desvantagem: bool = False) -> dict[str, Any]:
        if vantagem or desvantagem:
            pass
        else:
            vantagem, desvantagem = self._consumir_modificadores_rolagem()
        resultado = calcular_salvaguarda(
            self.personagem.atributos,
            atributo.lower(),
            self.personagem.nivel,
            self.personagem.proficiencias,
            dificuldade,
            vantagem,
            desvantagem,
        )
        self.ultimo_resultado_teste = {
            "tipo": "salvaguarda",
            "atributo": atributo,
            "resultado": resultado.__dict__,
        }
        self.historico_mundo.append(f"Salvaguarda: {resultado.texto} contra {dificuldade}.")
        self._registrar_linha_tempo("teste", f"Salvaguarda {atributo}", resultado.grau)
        self._registrar_memoria_acao(f"Salvaguarda em {atributo}")
        self.salvar()
        return {
            "sucesso": resultado.sucesso,
            "texto": resultado.texto,
            "total": resultado.total,
            "grau": resultado.grau,
            "margem": resultado.margem,
            "efeito_narrativo": resultado.efeito_narrativo,
        }

    def rolar_d20(self) -> str:
        resultado = rolar_dado(20)
        return f"d20: {resultado.valor_natural} + {resultado.modificador} = {resultado.total}"

    def adicionar_item(self, nome: str, quantidade: int = 1, descricao: str = "") -> None:
        for item in self.personagem.inventario:
            if item.nome == nome:
                item.quantidade += quantidade
                self.salvar()
                return
        self.personagem.inventario.append(ItemInventario(nome=nome, quantidade=quantidade, descricao=descricao))
        self.salvar()

    def atualizar_item(self, indice: int, nome: str, quantidade: int, descricao: str) -> None:
        if indice < 0 or indice >= len(self.personagem.inventario):
            raise IndexError("Item de inventário inválido")
        self.personagem.inventario[indice].nome = nome
        self.personagem.inventario[indice].quantidade = quantidade
        self.personagem.inventario[indice].descricao = descricao
        self.salvar()

    def remover_item(self, indice: int) -> None:
        if indice < 0 or indice >= len(self.personagem.inventario):
            raise IndexError("Item de inventário inválido")
        del self.personagem.inventario[indice]
        self.salvar()

    def equipar_item(self, indice: int) -> None:
        if indice < 0 or indice >= len(self.personagem.inventario):
            raise IndexError("Item de inventário inválido")
        self.personagem.inventario[indice].equipado = True
        self.salvar()

    def desequipar_item(self, indice: int) -> None:
        if indice < 0 or indice >= len(self.personagem.inventario):
            raise IndexError("Item de inventário inválido")
        self.personagem.inventario[indice].equipado = False
        self.salvar()

    def usar_item(self, indice: int) -> str:
        if indice < 0 or indice >= len(self.personagem.inventario):
            raise IndexError("Item de inventário inválido")
        item = self.personagem.inventario[indice]
        if item.cura > 0:
            self.curar(item.cura)
            return f"Você usou {item.nome} e recuperou {item.cura} pontos de vida."
        if item.quantidade > 1:
            item.quantidade -= 1
        else:
            del self.personagem.inventario[indice]
        self.salvar()
        return f"Você usou {item.nome}."

    def receber_dano(self, quantidade: int) -> None:
        self.personagem.pontos_vida_atual = max(0, self.personagem.pontos_vida_atual - quantidade)
        if quantidade > 0:
            self._adicionar_estado_personagem("ferido")
            if quantidade >= 3:
                self._adicionar_estado_personagem("assustado")
        if self.personagem.pontos_vida_atual == 0 and self.combate_ativo:
            self.combate_ativo = False
            self.status_combate = "derrota"
            self.historico_combate.append("Derrota: seu personagem caiu.")
        self.salvar()

    def curar(self, quantidade: int) -> None:
        self.personagem.pontos_vida_atual = min(self.personagem.pontos_vida_maximos, self.personagem.pontos_vida_atual + quantidade)
        if self.personagem.pontos_vida_atual > max(1, self.personagem.pontos_vida_maximos // 2):
            self._remover_estado_personagem("ferido")
        self.historico_combate.append(f"Cura recebida: {quantidade}")
        self.salvar()

    def iniciar_combate(self) -> str:
        if self.combate_ativo:
            return "O combate já está em andamento."
        self.combate_ativo = True
        self.status_combate = "em_andamento"
        self.inimigos_ativos = [
            {
                "id": "goblin_01",
                "nome": "Goblin da Névoa",
                "pontos_vida": 8,
                "vida_maxima": 8,
                "classe_armadura": 13,
                "modificador_destreza": 2,
                "bonus_ataque": 4,
                "dado_dano": 6,
                "distancia": "próximo",
                "comportamento": "agressivo",
                "tipo": "corpo_a_corpo",
                "estado": "esperto",
            },
            {
                "id": "goblin_02",
                "nome": "Goblin das Ruínas",
                "pontos_vida": 6,
                "vida_maxima": 6,
                "classe_armadura": 12,
                "modificador_destreza": 1,
                "bonus_ataque": 3,
                "dado_dano": 4,
                "distancia": "distante",
                "comportamento": "arqueiro",
                "tipo": "distancia",
                "estado": "em_cobertura",
            },
            {
                "id": "espectro_01",
                "nome": "Espectro da Capela",
                "pontos_vida": 10,
                "vida_maxima": 10,
                "classe_armadura": 14,
                "modificador_destreza": 3,
                "bonus_ataque": 5,
                "dado_dano": 8,
                "distancia": "fora de alcance",
                "comportamento": "assombrar",
                "tipo": "especial",
                "estado": "assombrando",
            },
        ]
        self.total_inimigos_no_encontro = len(self.inimigos_ativos)
        iniciativa_jogador = rolar_dado(20).total + self.personagem.iniciativa
        iniciativas_inimigos = []
        for inimigo in self.inimigos_ativos:
            iniciativa = rolar_dado(20).total + inimigo["modificador_destreza"]
            inimigo["iniciativa"] = iniciativa
            iniciativas_inimigos.append((inimigo["id"], iniciativa))
        if all(iniciativa_jogador >= iniciativa for _, iniciativa in iniciativas_inimigos):
            self.ordem_turnos = ["jogador"] + [inimigo_id for inimigo_id, _ in sorted(iniciativas_inimigos, key=lambda item: item[1], reverse=True)]
        else:
            self.ordem_turnos = [inimigo_id for inimigo_id, _ in sorted(iniciativas_inimigos, key=lambda item: item[1], reverse=True)]
            self.ordem_turnos.append("jogador")
        self.turno_atual = 0
        self.rodada_atual = 1
        resumo_iniciativa = ", ".join(
            [f"você {iniciativa_jogador}"]
            + [f"{inimigo['nome']} {inimigo['iniciativa']}" for inimigo in self.inimigos_ativos]
        )
        self.historico_combate.append(f"Combate iniciado. Iniciativa: {resumo_iniciativa}.")
        self.salvar()
        if self.turno_em_andamento() == "jogador":
            return f"O combate começou. Sua iniciativa foi {iniciativa_jogador}. Seu turno."
        primeiro = self._inimigo_por_turno_atual()
        mensagem = f"O combate começou. {primeiro['nome']} age primeiro."
        self.executar_turno_inimigo()
        return mensagem

    def turno_em_andamento(self) -> str:
        if not self.combate_ativo or not self.ordem_turnos:
            return "nenhum"
        indice = self.turno_atual
        while indice < len(self.ordem_turnos):
            turno = self.ordem_turnos[indice]
            if turno == "jogador":
                return turno
            try:
                self._inimigo_por_id(turno)
                return turno
            except KeyError:
                indice += 1
        return "nenhum"

    def resumo_turno(self) -> str:
        if not self.combate_ativo:
            return "Nenhum combate em andamento."
        turno = self.turno_em_andamento()
        if turno == "jogador":
            ator = "você"
        else:
            ator = self._inimigo_por_turno_atual()["nome"]
        return f"Rodada {self.rodada_atual}, turno de {ator}."

    def alcance_disponivel(self) -> list[str]:
        return ["corpo a corpo", "próximo", "distante", "fora de alcance"]

    def _inimigo_por_id(self, inimigo_id: str) -> dict[str, Any]:
        for inimigo in self.inimigos_ativos:
            if inimigo["id"] == inimigo_id:
                return inimigo
        raise KeyError(f"Inimigo desconhecido: {inimigo_id}")

    def _inimigo_por_turno_atual(self) -> dict[str, Any]:
        turno = self.turno_em_andamento()
        if turno in {"nenhum", "jogador"}:
            raise ValueError("Turno atual não pertence a um inimigo.")
        return self._inimigo_por_id(turno)

    def inimigos_resumidos(self) -> list[dict[str, Any]]:
        return [
            {
                "id": inimigo["id"],
                "nome": inimigo["nome"],
                "pontos_vida": inimigo["pontos_vida"],
                "classe_armadura": inimigo["classe_armadura"],
                "estado": inimigo.get("estado", "normal"),
                "distancia": inimigo.get("distancia", "próximo"),
            }
            for inimigo in self.inimigos_ativos
        ]

    def _dano_com_bonus(self, faces: int, bonus: int) -> tuple[int, int]:
        dado = rolar_dado(faces)
        dano = max(1, dado.total + bonus)
        return dado.valor_natural, dano

    def _alcance_permite_ataque(self, inimigo: dict[str, Any], alcance: str) -> bool:
        if inimigo.get("distancia") == "fora de alcance":
            return alcance == "distante"
        if inimigo.get("distancia") == "distante":
            return alcance in {"distante", "próximo"}
        if inimigo.get("distancia") == "próximo":
            return alcance in {"próximo", "corpo a corpo"}
        return alcance == "corpo a corpo"

    def mover_alvo(self, inimigo_id: str, nova_distancia: str) -> str:
        inimigo = self._inimigo_por_id(inimigo_id)
        if nova_distancia not in self.alcance_disponivel():
            return "Distância inválida."
        inimigo["distancia"] = nova_distancia
        self.historico_combate.append(f"{inimigo['nome']} agora está em {nova_distancia}.")
        self.salvar()
        return f"{inimigo['nome']} agora está em {nova_distancia}."

    def atacar_inimigo(self, alcance_alvo: str = "corpo a corpo") -> str:
        if not self.combate_ativo:
            return "Não há combate em andamento."
        if self.turno_em_andamento() != "jogador":
            return "Ainda não é o seu turno."
        if alcance_alvo not in self.alcance_disponivel():
            return "Alcance inválido."
        vantagem, desvantagem = self._consumir_modificadores_rolagem()
        rolagem = rolar_dado(20)
        if vantagem or desvantagem:
            rolagem2 = rolar_dado(20)
            natural = max(rolagem.valor_natural, rolagem2.valor_natural) if vantagem else min(rolagem.valor_natural, rolagem2.valor_natural)
            rolagem = ResultadoRolagem(faces=20, valor_natural=natural, modificador=0)
        bonus_ataque = self.personagem.modificador("forca") + self.personagem.bonus_proficiencia
        total = rolagem.total + bonus_ataque
        inimigo = None
        for candidato in self.inimigos_ativos:
            if self._alcance_permite_ataque(candidato, alcance_alvo):
                inimigo = candidato
                break
        if inimigo is None:
            return f"Nenhum inimigo está ao alcance {alcance_alvo}."
        classe_armadura = inimigo["classe_armadura"]
        mensagem = (
            f"Você tenta um ataque em {alcance_alvo}. "
            f"Rola {rolagem.valor_natural} no d20, soma {bonus_ataque:+d} e totaliza {total}. "
            f"Classe de Armadura alvo: {classe_armadura}."
        )
        acertou = False
        dano = 0
        if rolagem.valor_natural == 20:
            dado_natural, dano_base = self._dano_com_bonus(8, self.personagem.modificador("forca"))
            dano = dano_base * 2
            acertou = True
            mensagem += f" Acerto crítico. Dano base {dado_natural} dobrado para {dano}."
        elif rolagem.valor_natural == 1:
            mensagem += " Falha crítica."
        elif total >= classe_armadura:
            dado_natural, dano = self._dano_com_bonus(8, self.personagem.modificador("forca"))
            acertou = True
            mensagem += (
                f" Acerto. Dano com d8 {dado_natural} e modificador {self.personagem.modificador('forca'):+d} = {dano}."
            )
        else:
            mensagem += " Falha."
        if acertou:
            inimigo["pontos_vida"] -= dano
            mensagem += f" Vida do alvo {inimigo['nome']}: {max(0, inimigo['pontos_vida'])}."
            if inimigo["pontos_vida"] <= max(1, inimigo.get("vida_maxima", inimigo["pontos_vida"] + dano) // 2):
                inimigo["estado"] = "ferido"
            if inimigo["pontos_vida"] <= 2:
                inimigo["estado"] = "cansado"
        if inimigo["pontos_vida"] <= 0:
            self.inimigos_ativos = [outro for outro in self.inimigos_ativos if outro["id"] != inimigo["id"]]
            mensagem += f" {inimigo['nome']} foi derrotado."
            if not self.inimigos_ativos:
                self.combate_ativo = False
                self.status_combate = "vitoria"
                self._conceder_recompensas_vitoria()
                self.historico_combate.append(mensagem)
                self.historico_combate.append("Vitória: todos os inimigos foram derrotados.")
                self.salvar()
                return mensagem + " Vitória! Todos os inimigos foram derrotados."
        self.historico_combate.append(mensagem)
        self._avancar_turno()
        self.salvar()
        return mensagem

    def defender(self) -> str:
        if not self.combate_ativo:
            return "Não há combate em andamento."
        if self.turno_em_andamento() != "jogador":
            return "Ainda não é o seu turno."
        mensagem = "Você assume postura defensiva."
        self._remover_estado_personagem("assustado")
        self.vantagem_proxima_rolagem = True
        self.historico_combate.append(mensagem)
        self._avancar_turno()
        self.salvar()
        return mensagem

    def passar_turno(self) -> str:
        if not self.combate_ativo:
            return "Não há combate em andamento."
        self.historico_combate.append("O jogador passou o turno.")
        self._adicionar_estado_personagem("cansado")
        self._avancar_turno()
        self.salvar()
        return "Turno passado."

    def encerrar_combate(self) -> str:
        if not self.combate_ativo:
            return "Não há combate em andamento."
        self.combate_ativo = False
        self.status_combate = "encerrado"
        self.historico_combate.append("Combate encerrado.")
        self.salvar()
        return "Combate encerrado."

    def executar_turno_inimigo(self) -> str:
        if not self.combate_ativo:
            return "Não há combate em andamento."
        rolagem = rolar_dado(20)
        inimigo = self._inimigo_por_turno_atual()
        bonus_ataque = inimigo["bonus_ataque"]
        total = rolagem.total + bonus_ataque
        classe_armadura = self.personagem.classe_armadura
        if rolagem.valor_natural == 20:
            dado_natural, dano = self._dano_com_bonus(inimigo["dado_dano"], bonus_ataque)
            dano *= 2
            self.receber_dano(dano)
            texto = (
                f"{inimigo['nome']} rola {rolagem.valor_natural} no d20, soma {bonus_ataque:+d} e totaliza {total}. "
                f"Acerto crítico. Dano base {dado_natural} dobrado para {dano}."
            )
        elif rolagem.valor_natural == 1:
            texto = f"{inimigo['nome']} rola 1 no d20 e falha criticamente."
        elif total >= classe_armadura:
            dado_natural, dano = self._dano_com_bonus(inimigo["dado_dano"], bonus_ataque)
            self.receber_dano(dano)
            texto = (
                f"{inimigo['nome']} rola {rolagem.valor_natural} no d20, soma {bonus_ataque:+d} e totaliza {total}. "
                f"Acerto. Sua Classe de Armadura é {classe_armadura}. "
                f"Dano: d{inimigo['dado_dano']} {dado_natural} + {bonus_ataque:+d} = {dano}."
            )
        else:
            texto = (
                f"{inimigo['nome']} rola {rolagem.valor_natural} no d20, soma {bonus_ataque:+d} e totaliza {total}. "
                f"Falha contra sua Classe de Armadura {classe_armadura}."
            )
        self.historico_combate.append(texto)
        self._avancar_turno()
        self.salvar()
        return texto

    def fugir_combate(self) -> str:
        if not self.combate_ativo:
            return "Não há combate em andamento."
        vantagem, desvantagem = self._consumir_modificadores_rolagem()
        rolagem = rolar_dado(20)
        if vantagem or desvantagem:
            rolagem2 = rolar_dado(20)
            natural = max(rolagem.valor_natural, rolagem2.valor_natural) if vantagem else min(rolagem.valor_natural, rolagem2.valor_natural)
            rolagem = ResultadoRolagem(faces=20, valor_natural=natural, modificador=0)
        total = rolagem.total + self.personagem.modificador("destreza")
        dificuldade = 12 + len(self.inimigos_ativos)
        if total >= dificuldade:
            self.combate_ativo = False
            self.status_combate = "fuga"
            self.historico_combate.append(
                f"Fuga bem-sucedida: {rolagem.valor_natural} + {self.personagem.modificador('destreza'):+d} = {total} contra {dificuldade}."
            )
            self.salvar()
            return "Você consegue fugir do combate."
        self.historico_combate.append(
            f"Tentativa de fuga falhou: {rolagem.valor_natural} + {self.personagem.modificador('destreza'):+d} = {total} contra {dificuldade}."
        )
        self._avancar_turno()
        self.salvar()
        return "Você tenta fugir, mas não consegue."

    def _conceder_recompensas_vitoria(self) -> None:
        ganho_xp = 40 + (25 * max(1, self.total_inimigos_no_encontro))
        self.personagem.experiencia += ganho_xp
        etapa_atual = str(self.missao_principal.get("etapa", "")).lower()
        if any(palavra in etapa_atual for palavra in ("capela", "ameaça", "origem", "confrontada")):
            self._concluir_missao_principal(
                "A origem da névoa foi confrontada",
                "A missão principal avançou para sua conclusão após a vitória em combate.",
            )
        else:
            self.missao_principal["etapa"] = "A origem da névoa foi confrontada"
            self.missao_principal["status"] = "em_andamento"
        recompensa_item = ItemInventario(
            nome="Amuleto da Capela",
            quantidade=1,
            descricao="Um amuleto frio encontrado entre os destroços.",
            equipado=False,
            categoria="tesouro",
        )
        self.personagem.inventario.append(recompensa_item)
        self._marcar_missao_secundaria(
            "missa_ferreiro",
            "concluida",
            "Concluída",
            "Você leva as provas ao ferreiro. Ele as examina em silêncio e reconhece a marca antiga.",
        )
        if self.missao_principal["status"] != "concluida":
            self.missao_principal["etapa"] = "Rumo à capela após a ajuda do ferreiro"
        self.historico_mundo.append(f"Vitória em combate. Experiência ganha: {ganho_xp}.")
        self.historico_mundo.append("Recebeu o Amuleto da Capela como recompensa.")
        self.historico_mundo.append(
            "Você leva as provas ao ferreiro. Ele as examina em silêncio, reconhece a marca antiga e pede que você continue até a capela."
        )
        self.historico_mundo.append("A missão secundária 'Levar provas ao ferreiro' foi concluída.")
        while self.personagem.experiencia >= self.personagem.experiencia_para_proximo_nivel:
            self.personagem.experiencia -= self.personagem.experiencia_para_proximo_nivel
            self.personagem.nivel += 1
            self.personagem.pontos_vida_maximos += 5
            self.personagem.pontos_vida_atual = self.personagem.pontos_vida_maximos
            self.historico_mundo.append(f"Subiu para o nível {self.personagem.nivel}.")
        self._registrar_memoria_acao("A vitória em combate fortaleceu a ligação com o mistério de Valedouro.")
        self.salvar()

    def _avancar_turno(self) -> None:
        if not self.combate_ativo or not self.ordem_turnos:
            return
        self.turno_atual = (self.turno_atual + 1) % len(self.ordem_turnos)
        if self.turno_atual == 0:
            self.rodada_atual += 1
        self.ordem_turnos = [turno for turno in self.ordem_turnos if turno == "jogador" or any(inimigo["id"] == turno for inimigo in self.inimigos_ativos)]
        if not self.ordem_turnos:
            self.combate_ativo = False
            self.status_combate = "vitoria"
            return
        self.turno_atual = min(self.turno_atual, len(self.ordem_turnos) - 1)
        if self.turno_em_andamento() == "inimigo" and self.combate_ativo:
            self.executar_turno_inimigo()

    def _turno_agressivo(self, inimigo: dict[str, Any]) -> str:
        if inimigo.get("tipo") == "especial":
            self.desvantagem_proxima_rolagem = True
        rolagem = rolar_dado(20)
        bonus_ataque = inimigo["bonus_ataque"]
        total = rolagem.total + bonus_ataque
        classe_armadura = self.personagem.classe_armadura
        if total >= classe_armadura:
            dado_natural, dano = self._dano_com_bonus(inimigo["dado_dano"], bonus_ataque)
            self.receber_dano(dano)
            texto = f"{inimigo['nome']} avança e ataca de perto, causando {dano} de dano."
        else:
            texto = f"{inimigo['nome']} avança, mas erra o golpe."
        self.historico_combate.append(texto)
        self._avancar_turno()
        self.salvar()
        return texto

    def _turno_arqueiro(self, inimigo: dict[str, Any]) -> str:
        rolagem = rolar_dado(20)
        total = rolagem.total + inimigo["bonus_ataque"]
        if total >= self.personagem.classe_armadura:
            dano_natural, dano = self._dano_com_bonus(inimigo["dado_dano"], inimigo["bonus_ataque"])
            self.receber_dano(dano)
            texto = f"{inimigo['nome']} dispara uma flecha contra você e causa {dano} de dano."
        else:
            texto = f"{inimigo['nome']} dispara de longe, mas a flecha passa ao lado."
        self.historico_combate.append(texto)
        self._avancar_turno()
        self.salvar()
        return texto

    def _turno_assombrar(self, inimigo: dict[str, Any]) -> str:
        self.historico_combate.append(f"{inimigo['nome']} sussurra entre as sombras e espalha medo.")
        self.personagem.classe_armadura = max(10, self.personagem.classe_armadura - 1)
        self.desvantagem_proxima_rolagem = True
        self.historico_mundo.append(f"{inimigo['nome']} assombrou o campo de batalha.")
        self._avancar_turno()
        self.salvar()
        return f"{inimigo['nome']} assombra o combate. Sua defesa sofre pressão espiritual."

    def _turno_recuar(self, inimigo: dict[str, Any]) -> str:
        inimigo["distancia"] = "fora de alcance"
        self.historico_combate.append(f"{inimigo['nome']} recua e tenta manter distância.")
        self.vantagem_proxima_rolagem = True
        self._avancar_turno()
        self.salvar()
        return f"{inimigo['nome']} recua para fora do alcance."

    def _turno_chamar_reforcos(self, inimigo: dict[str, Any]) -> str:
        novo_id = f"reforco_{len(self.inimigos_ativos) + 1}"
        self.inimigos_ativos.append(
            {
                "id": novo_id,
                "nome": "Reforço da Névoa",
                "pontos_vida": 4,
                "classe_armadura": 11,
                "modificador_destreza": 1,
                "bonus_ataque": 2,
                "dado_dano": 4,
                "distancia": "distante",
                "comportamento": "agressivo",
                "tipo": "reforco",
            }
        )
        self.ordem_turnos.insert(max(1, self.turno_atual), novo_id)
        self.historico_combate.append(f"{inimigo['nome']} chama reforços da neblina.")
        self.historico_mundo.append("Novos reforços entraram no combate.")
        self._avancar_turno()
        self.salvar()
        return f"{inimigo['nome']} chama reforços para o combate."

    def cor_do_inimigo(self, inimigo: dict[str, Any]) -> str:
        tipo = inimigo.get("tipo", "especial")
        estado = inimigo.get("estado", "normal")
        if estado == "ferido":
            return "#b86b4b"
        if estado == "cansado":
            return "#8b7a3e"
        return {
            "corpo_a_corpo": "#8b6b3e",
            "distancia": "#4d6d8b",
            "especial": "#6d4d8b",
            "reforco": "#8b3e3e",
        }.get(tipo, "#6b5439")

    def simbolo_do_inimigo(self, inimigo: dict[str, Any]) -> str:
        tipo = inimigo.get("tipo", "especial")
        estado = inimigo.get("estado", "normal")
        if estado == "ferido":
            return "✦"
        return {
            "corpo_a_corpo": "⚔",
            "distancia": "🏹",
            "especial": "👻",
            "reforco": "✦",
        }.get(tipo, "◆")
