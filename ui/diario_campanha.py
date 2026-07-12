from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QBrush, QColor, QFont
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QScrollArea,
    QSplitter,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from game.motor_jogo import MotorJogo


class JanelaDiarioCampanha(QDialog):
    def __init__(self, motor_jogo: MotorJogo, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.motor_jogo = motor_jogo
        self.setWindowTitle("Diário da Campanha")
        self.resize(1080, 760)
        self._construir_interface()
        self._atualizar_filtros()
        self._atualizar_lista()
        self._aplicar_estilo()

    def _construir_interface(self) -> None:
        layout = QVBoxLayout(self)

        topo = QHBoxLayout()
        self.campo_busca = QLineEdit()
        self.campo_busca.setPlaceholderText("Buscar no diário...")
        self.campo_busca.textChanged.connect(self._atualizar_lista)
        self.caixa_sessao = QComboBox()
        self.caixa_missao = QComboBox()
        self.caixa_npc = QComboBox()
        self.caixa_sessao.currentIndexChanged.connect(self._atualizar_lista)
        self.caixa_missao.currentIndexChanged.connect(self._atualizar_lista)
        self.caixa_npc.currentIndexChanged.connect(self._atualizar_lista)
        topo.addWidget(QLabel("Busca"))
        topo.addWidget(self.campo_busca, stretch=2)
        topo.addWidget(QLabel("Sessão"))
        topo.addWidget(self.caixa_sessao)
        topo.addWidget(QLabel("Missão"))
        topo.addWidget(self.caixa_missao)
        topo.addWidget(QLabel("NPC"))
        topo.addWidget(self.caixa_npc)
        layout.addLayout(topo)

        self.lista_entradas = QListWidget()
        self.lista_entradas.currentRowChanged.connect(self._mostrar_detalhe)
        self.painel_detalhe = QTextEdit()
        self.painel_detalhe.setReadOnly(True)
        self.painel_detalhe.setPlaceholderText("Selecione uma entrada para ver os detalhes.")
        self.painel_ramificacoes = QListWidget()
        self.area_sessoes = QScrollArea()
        self.area_sessoes.setWidgetResizable(True)
        self.container_sessoes = QWidget()
        self.layout_sessoes = QVBoxLayout(self.container_sessoes)
        self.layout_sessoes.setContentsMargins(0, 0, 0, 0)
        self.layout_sessoes.setSpacing(8)
        self.area_sessoes.setWidget(self.container_sessoes)

        divisao = QSplitter()
        painel_esquerdo = QWidget()
        layout_esquerdo = QVBoxLayout(painel_esquerdo)
        layout_esquerdo.addWidget(QLabel("Entradas do diário"))
        layout_esquerdo.addWidget(self.lista_entradas)

        painel_direito = QWidget()
        layout_direito = QVBoxLayout(painel_direito)
        layout_direito.addWidget(QLabel("Linha do tempo da campanha"))
        layout_direito.addWidget(self.area_sessoes, stretch=1)
        layout_direito.addWidget(QLabel("Detalhes"))
        layout_direito.addWidget(self.painel_detalhe, stretch=2)
        layout_direito.addWidget(QLabel("Bifurcações permanentes"))
        layout_direito.addWidget(self.painel_ramificacoes, stretch=1)

        divisao.addWidget(painel_esquerdo)
        divisao.addWidget(painel_direito)
        divisao.setStretchFactor(0, 2)
        divisao.setStretchFactor(1, 3)
        layout.addWidget(divisao, stretch=1)

    def _aplicar_estilo(self) -> None:
        self.setStyleSheet(
            """
            QDialog {
                background-color: #16120f;
                color: #f2dfc3;
            }
            QLabel {
                color: #f0d6ac;
                font-weight: 600;
            }
            QLineEdit, QComboBox, QTextEdit, QListWidget {
                background-color: #221b16;
                border: 1px solid #8a6440;
                border-radius: 10px;
                padding: 8px;
                color: #f7ead4;
                selection-background-color: #b67d37;
            }
            QComboBox::drop-down {
                border: none;
                width: 24px;
            }
            QSplitter::handle {
                background-color: #3a2a1e;
            }
            QListWidget::item {
                padding: 6px 4px;
            }
            QListWidget::item:selected {
                background-color: #7a562f;
                color: #fff3df;
            }
            QPushButton[cardSessao="true"] {
                text-align: left;
                background-color: #201914;
                border: 1px solid #8a6440;
                border-radius: 12px;
                padding: 10px;
                color: #f7ead4;
                white-space: pre-wrap;
            }
            QPushButton[cardSessao="true"][selecionado="true"] {
                background-color: #5f431f;
                border: 1px solid #d4a85c;
                color: #fff4dd;
                font-weight: 700;
            }
            QTextEdit {
                min-height: 180px;
            }
            """
        )

    def _atualizar_filtros(self) -> None:
        self.caixa_sessao.clear()
        self.caixa_missao.clear()
        self.caixa_npc.clear()
        self.caixa_sessao.addItem("Todas as sessões", None)
        for sessao in self.motor_jogo.diario_sessoes:
            if isinstance(sessao, dict):
                self.caixa_sessao.addItem(sessao.get("titulo", "Sessão"), sessao.get("id"))
        self.caixa_missao.addItem("Todas as missões", None)
        missao = self.motor_jogo.missao_principal
        if isinstance(missao, dict):
            self.caixa_missao.addItem(missao.get("titulo", "Missão principal"), missao.get("id"))
        for dados in self.motor_jogo.missoes_secundarias.values():
            if isinstance(dados, dict):
                self.caixa_missao.addItem(dados.get("titulo", "Missão"), dados.get("id"))
        self.caixa_npc.addItem("Todos os NPCs", None)
        for npc in self.motor_jogo.npcs:
            if isinstance(npc, dict):
                self.caixa_npc.addItem(npc.get("nome", "NPC"), npc.get("id"))

    def _coletar_entradas(self) -> list[dict[str, object]]:
        texto_busca = self.campo_busca.text().strip().lower()
        sessao_id = self.caixa_sessao.currentData()
        missao_id = self.caixa_missao.currentData()
        npc_id = self.caixa_npc.currentData()
        entradas = self.motor_jogo.obter_entradas_diario(
            sessao_id if isinstance(sessao_id, str) else None,
            missao_id if isinstance(missao_id, str) else None,
            npc_id if isinstance(npc_id, str) else None,
        )
        if not texto_busca:
            return entradas
        filtradas: list[dict[str, object]] = []
        for entrada in entradas:
            partes = [
                str(entrada.get("texto", "")),
                str(entrada.get("impacto", "")),
                str(entrada.get("tipo", "")),
                str(entrada.get("etiqueta", "")),
            ]
            if any(texto_busca in parte.lower() for parte in partes):
                filtradas.append(entrada)
        return filtradas

    def _atualizar_lista(self) -> None:
        entradas = self._coletar_entradas()
        self.lista_entradas.clear()
        for entrada in entradas[-100:]:
            rodada = entrada.get("rodada", "?")
            turno = entrada.get("turno", "")
            texto = entrada.get("texto", "")
            impacto = entrada.get("impacto", "")
            etiqueta = entrada.get("etiqueta", "Narrativa")
            if entrada.get("eh_bifurcacao"):
                prefixo = "[BIF]"
            elif entrada.get("eh_missao"):
                prefixo = "[MISSAO]"
            elif entrada.get("eh_npc_importante"):
                prefixo = "[NPC]"
            elif entrada.get("destaque"):
                prefixo = "[*]"
            else:
                prefixo = "[ ]"
            item = QListWidgetItem(f"{prefixo} R{rodada} | {turno} | {texto} [{impacto}] - {etiqueta}")
            fonte = item.font()
            if entrada.get("destaque"):
                fonte.setBold(True)
                item.setFont(fonte)
                item.setBackground(QColor("#2d2219"))
                if entrada.get("eh_bifurcacao"):
                    item.setForeground(QBrush(QColor("#f2c572")))
                elif entrada.get("eh_missao"):
                    item.setForeground(QBrush(QColor("#f7df9c")))
                elif entrada.get("eh_npc_importante"):
                    item.setForeground(QBrush(QColor("#d5a6ff")))
                else:
                    item.setForeground(QBrush(QColor("#f7ead4")))
            self.lista_entradas.addItem(item)

        self._atualizar_cartoes_sessoes()

        self.painel_ramificacoes.clear()
        detalhes_ramificacoes = self.motor_jogo._detalhes_ramificacoes_historia()
        if not detalhes_ramificacoes:
            self.painel_ramificacoes.addItem("Nenhuma bifurcação permanente ainda.")
        else:
            for ramo in detalhes_ramificacoes:
                titulo = ramo.get("titulo", ramo.get("codigo", "Ramificação"))
                descricao = ramo.get("descricao", "")
                self.painel_ramificacoes.addItem(f"{titulo} - {descricao}")

        if self.lista_entradas.count():
            self.lista_entradas.setCurrentRow(0)
        else:
            self.painel_detalhe.clear()

    def _atualizar_cartoes_sessoes(self) -> None:
        while self.layout_sessoes.count():
            item = self.layout_sessoes.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()
        resumos = self.motor_jogo.resumo_sessoes_diario()
        sessao_atual = self.caixa_sessao.currentData()
        if not resumos:
            vazio = QLabel("Nenhuma sessão registrada ainda.")
            vazio.setWordWrap(True)
            self.layout_sessoes.addWidget(vazio)
            self.layout_sessoes.addStretch(1)
            return
        for resumo in resumos:
            botao = QPushButton()
            botao.setProperty("cardSessao", True)
            botao.setProperty("selecionado", resumo.get("id") == sessao_atual)
            titulo = str(resumo.get("titulo", "Sessão"))
            entradas = resumo.get("entradas", 0)
            missao_eventos = resumo.get("eventos_missao", 0)
            npc_eventos = resumo.get("eventos_npc", 0)
            bifurcacoes = resumo.get("bifurcacoes", 0)
            ultima = str(resumo.get("ultima_entrada", "")).strip()
            botao.setText(
                f"{titulo}\n"
                f"Entradas: {entradas} | Missões: {missao_eventos} | NPCs: {npc_eventos} | Bifurcações: {bifurcacoes}\n"
                f"Último evento: {ultima or 'Sem entradas recentes.'}"
            )
            botao.setMinimumHeight(92)
            botao.clicked.connect(
                lambda _checked=False, sessao_id=resumo.get("id"): self._selecionar_sessao(sessao_id)
            )
            self.layout_sessoes.addWidget(botao)
        self.layout_sessoes.addStretch(1)

    def _selecionar_sessao(self, sessao_id: object) -> None:
        if not isinstance(sessao_id, str):
            return
        indice = self.caixa_sessao.findData(sessao_id)
        if indice >= 0:
            self.caixa_sessao.setCurrentIndex(indice)
            self._atualizar_lista()

    def _mostrar_detalhe(self, indice: int) -> None:
        entradas = self._coletar_entradas()
        if indice < 0 or indice >= len(entradas):
            self.painel_detalhe.clear()
            return
        entrada = entradas[indice]
        linhas = [
            f"Texto: {entrada.get('texto', '')}",
            f"Tipo: {entrada.get('tipo', '')}",
            f"Impacto: {entrada.get('impacto', '')}",
            f"Rodada: {entrada.get('rodada', '')}",
            f"Turno: {entrada.get('turno', '')}",
            f"Missão: {entrada.get('missao_id', '')}",
            f"NPC: {entrada.get('npc_id', '')}",
            f"Sessão: {entrada.get('sessao_id', '')}",
            f"Etiqueta: {entrada.get('etiqueta', '')}",
            f"Destaque: {'sim' if entrada.get('destaque') else 'não'}",
        ]
        self.painel_detalhe.setPlainText("\n".join(linhas))
