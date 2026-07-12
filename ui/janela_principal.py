from __future__ import annotations

from html import escape

from PySide6.QtCore import QEasingCurve, QPropertyAnimation, QTimer
from PySide6.QtGui import QAction, QColor, QBrush, QTextCursor, QFont
from PySide6.QtWidgets import (
    QDialog,
    QFrame,
    QHBoxLayout,
    QGridLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QProgressBar,
    QStackedWidget,
    QSizePolicy,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from app.configuracao import ConfiguracaoApp
from game.motor_jogo import MotorJogo
from ui.configuracoes import JanelaConfiguracoes
from ui.diario_campanha import JanelaDiarioCampanha
from ui.gerenciar_campanhas import JanelaGerenciarCampanhas
from ui.ficha_completa import JanelaFichaCompleta
from ui.tela_inicio import CriadorPersonagem, TelaInicial


ESTILO_QSS = """
QMainWindow {
    background: #11110f;
    color: #e6d7b8;
}
QWidget {
    font-size: 14px;
    color: #e6d7b8;
}
QFrame#painelLateral, QFrame#painelCentral {
    background: #1b1815;
    border: 1px solid #5b4630;
    border-radius: 10px;
}
QTextEdit, QListWidget, QLineEdit {
    background: #231f1b;
    border: 1px solid #6b5439;
    border-radius: 8px;
    color: #f0e1c2;
    selection-background-color: #7b5b2b;
}
QPushButton {
    background: #3b2e21;
    border: 1px solid #9b7a4a;
    padding: 8px 12px;
    border-radius: 8px;
}
QPushButton:hover {
    background: #5b4630;
}
QLabel#tituloPrincipal {
    font-size: 26px;
    font-weight: bold;
    color: #d8b86a;
}
QProgressBar {
    background: #2b241d;
    border: 1px solid #6b5439;
    border-radius: 6px;
    text-align: center;
    height: 16px;
}
QProgressBar::chunk {
    background: #8b6b3e;
    border-radius: 6px;
}
QFrame#painelCombate {
    background: rgba(37, 31, 25, 0.95);
    border: 1px solid #8b6b3e;
    border-radius: 12px;
    padding: 8px;
}
QLabel#rotuloTurnoCombate {
    color: #f7d58a;
    font-weight: bold;
    padding: 6px 8px;
    background: rgba(139, 107, 62, 0.15);
    border: 1px solid rgba(139, 107, 62, 0.4);
    border-radius: 8px;
}
"""


class JanelaPrincipal(QMainWindow):
    def __init__(self, motor_jogo: MotorJogo, configuracao: ConfiguracaoApp) -> None:
        super().__init__()
        self.motor_jogo = motor_jogo
        self.configuracao = configuracao
        self.setWindowTitle(configuracao.nome_jogo)
        self.resize(1200, 800)
        self.setMinimumSize(1100, 720)
        self._aplicar_estilo_configuracao()
        self._construir_interface()
        self._atualizar_interface()

    def _construir_interface(self) -> None:
        central = QWidget()
        self.setCentralWidget(central)
        layout_principal = QHBoxLayout(central)

        self.empilhado = QStackedWidget()
        self.tela_inicio = TelaInicial()
        self.tela_inicio.botao_nova.clicked.connect(self._nova_campanha)
        self.tela_inicio.botao_continuar.clicked.connect(self._continuar_campanha)
        self.tela_inicio.botao_gerenciar.clicked.connect(self._gerenciar_campanhas)
        self.tela_inicio.botao_excluir.clicked.connect(self._excluir_campanha_selecionada)
        self.tela_inicio.botao_configuracoes.clicked.connect(self._mostrar_configuracoes)
        self.tela_inicio.botao_sair.clicked.connect(self.close)
        self.tela_inicio.lista_campanhas.itemDoubleClicked.connect(self._carregar_campanha_selecionada)
        self.empilhado.addWidget(self.tela_inicio)

        self.painel_lateral = QFrame(objectName="painelLateral")
        self.painel_lateral.setMinimumWidth(250)
        self.painel_lateral.setMaximumWidth(320)
        self.painel_lateral.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Expanding)
        layout_lateral = QVBoxLayout(self.painel_lateral)
        layout_lateral.setContentsMargins(10, 10, 10, 10)
        layout_lateral.setSpacing(8)

        self.rotulo_nome = QLabel("Aventureiro")
        self.rotulo_classe = QLabel("Classe: Guerreiro")
        self.rotulo_nivel = QLabel("Nível: 1")
        self.rotulo_vida = QLabel("Vida")
        self.barra_vida = QProgressBar()
        self.rotulo_experiencia = QLabel("Experiência")
        self.barra_experiencia = QProgressBar()
        self.rotulo_identidade = QLabel("Identidade: Guerreiro da Guarda")
        self.rotulo_pronome = QLabel("Pronome: ele/dele")
        self.rotulo_origem = QLabel("Origem: Valedouro")
        self.rotulo_epiteto = QLabel("Epíteto: -")
        self.rotulo_classe_armadura = QLabel("Classe de Armadura: 12")
        self.rotulo_missao_principal = QLabel()
        self.rotulo_missoes_secundarias = QLabel()
        self.rotulo_memoria = QLabel()
        self.rotulo_resumo_sessao = QLabel()
        self.rotulo_ramificacoes = QLabel()
        self.rotulo_estado_personagem = QLabel()
        self.rotulo_missao_principal.setWordWrap(True)
        self.rotulo_missoes_secundarias.setWordWrap(True)
        self.rotulo_memoria.setWordWrap(True)
        self.rotulo_resumo_sessao.setWordWrap(True)
        self.rotulo_ramificacoes.setWordWrap(True)
        self.rotulo_estado_personagem.setWordWrap(True)
        self.lista_inventario = QListWidget()
        self.botao_ficha = QPushButton("Abrir ficha completa")
        self.botao_ficha.clicked.connect(self._abrir_ficha)
        self.botao_diario = QPushButton("Abrir diário")
        self.botao_diario.clicked.connect(self._abrir_diario)

        layout_lateral.addWidget(self.rotulo_nome)
        layout_lateral.addWidget(self.rotulo_classe)
        layout_lateral.addWidget(self.rotulo_nivel)
        layout_lateral.addWidget(self.rotulo_identidade)
        layout_lateral.addWidget(self.rotulo_pronome)
        layout_lateral.addWidget(self.rotulo_origem)
        layout_lateral.addWidget(self.rotulo_epiteto)
        layout_lateral.addWidget(self.rotulo_vida)
        layout_lateral.addWidget(self.barra_vida)
        layout_lateral.addWidget(self.rotulo_experiencia)
        layout_lateral.addWidget(self.barra_experiencia)
        layout_lateral.addWidget(self.rotulo_classe_armadura)
        layout_lateral.addWidget(QLabel("Missão principal"))
        layout_lateral.addWidget(self.rotulo_missao_principal)
        layout_lateral.addWidget(QLabel("Missões secundárias"))
        layout_lateral.addWidget(self.rotulo_missoes_secundarias)
        layout_lateral.addWidget(QLabel("Memória persistente"))
        layout_lateral.addWidget(self.rotulo_memoria)
        layout_lateral.addWidget(QLabel("Resumo da sessão"))
        layout_lateral.addWidget(self.rotulo_resumo_sessao)
        layout_lateral.addWidget(QLabel("Bifurcações permanentes"))
        layout_lateral.addWidget(self.rotulo_ramificacoes)
        layout_lateral.addWidget(QLabel("Estados de combate"))
        layout_lateral.addWidget(self.rotulo_estado_personagem)
        layout_lateral.addWidget(QLabel("Inventário"))
        layout_lateral.addWidget(self.lista_inventario)
        layout_lateral.addWidget(self.botao_ficha)
        layout_lateral.addWidget(self.botao_diario)

        self.painel_central = QFrame(objectName="painelCentral")
        self.painel_central.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        layout_central = QVBoxLayout(self.painel_central)
        layout_central.setContentsMargins(10, 10, 10, 10)
        layout_central.setSpacing(8)
        faixa_topo = QHBoxLayout()
        self.titulo = QLabel("Crônicas do Abismo", objectName="tituloPrincipal")
        self.botao_voltar_menu = QPushButton("Voltar ao menu principal")
        self.botao_voltar_menu.clicked.connect(self._voltar_ao_menu_principal)
        faixa_topo.addWidget(self.titulo)
        faixa_topo.addStretch(1)
        faixa_topo.addWidget(self.botao_voltar_menu)
        self.area_narrativa = QTextEdit()
        self.area_narrativa.setReadOnly(True)
        self.area_narrativa.setLineWrapMode(QTextEdit.LineWrapMode.WidgetWidth)
        self.entrada_acao = QLineEdit()
        self.entrada_acao.setPlaceholderText("Digite sua ação livre aqui...")
        self.entrada_acao.returnPressed.connect(self._enviar_acao)
        self.botao_enviar = QPushButton("Enviar")
        self.botao_enviar.clicked.connect(self._enviar_acao)
        self.botao_d20 = QPushButton("Rolar d20")
        self.botao_d20.clicked.connect(self._rolar_d20)
        self.botao_iniciar_combate = QPushButton("Iniciar combate")
        self.botao_atacar_corpo = QPushButton("Atacar corpo a corpo")
        self.botao_atacar_proximo = QPushButton("Atacar alvo próximo")
        self.botao_atacar_distante = QPushButton("Atacar alvo distante")
        self.botao_atacar_longe = QPushButton("Atacar fora de alcance")
        self.botao_defender = QPushButton("Defender")
        self.botao_passar_turno = QPushButton("Passar turno")
        self.botao_encerrar_combate = QPushButton("Encerrar combate")
        self.botao_fugir = QPushButton("Fugir")
        self.botao_iniciar_combate.clicked.connect(self._iniciar_combate)
        self.botao_atacar_corpo.clicked.connect(lambda: self._atacar("corpo a corpo"))
        self.botao_atacar_proximo.clicked.connect(lambda: self._atacar("próximo"))
        self.botao_atacar_distante.clicked.connect(lambda: self._atacar("distante"))
        self.botao_atacar_longe.clicked.connect(lambda: self._atacar("fora de alcance"))
        self.botao_defender.clicked.connect(self._defender)
        self.botao_passar_turno.clicked.connect(self._passar_turno)
        self.botao_encerrar_combate.clicked.connect(self._encerrar_combate)
        self.botao_fugir.clicked.connect(self._fugir)
        self.rotulo_turno = QLabel("Nenhum combate em andamento.")
        self.rotulo_turno.setObjectName("rotuloTurnoCombate")
        self.rotulo_rolagem = QLabel("Mestre aguardando ação.")
        self.rotulo_proxima_acao = QLabel("Próxima ação sugerida: aguardando resposta da IA.")
        self.rotulo_proxima_acao.setWordWrap(True)
        self.rotulo_proxima_acao.setObjectName("rotuloSugestaoIA")
        self.lista_ordem_turnos = QListWidget()
        self.lista_ordem_turnos.setWordWrap(True)
        self.lista_inimigos = QListWidget()
        self.lista_inimigos.setWordWrap(True)
        self.lista_inimigos.setVisible(False)
        self.label_turno_ativo = QLabel("Turno aguardando combate.")
        self.label_turno_ativo.setObjectName("rotuloTurnoCombate")
        self.label_acao_contextual = QLabel("Ação disponível: narrar livremente fora de combate.")
        self.label_acao_contextual.setWordWrap(True)
        self.label_legenda = QLabel("Legenda: ⚔ corpo a corpo | 🏹 distância | 👻 especial | ✦ reforço")
        self.label_legenda.setWordWrap(True)

        painel_acoes = QWidget()
        grade_acoes = QGridLayout(painel_acoes)
        grade_acoes.setContentsMargins(0, 0, 0, 0)
        grade_acoes.setHorizontalSpacing(6)
        grade_acoes.setVerticalSpacing(6)
        botoes_acao = [
            self.botao_enviar,
            self.botao_d20,
            self.botao_iniciar_combate,
            self.botao_atacar_corpo,
            self.botao_atacar_proximo,
            self.botao_atacar_distante,
            self.botao_atacar_longe,
            self.botao_defender,
            self.botao_passar_turno,
            self.botao_encerrar_combate,
            self.botao_fugir,
        ]
        for indice, botao in enumerate(botoes_acao):
            botao.setMinimumWidth(150)
            grade_acoes.addWidget(botao, indice // 4, indice % 4)

        layout_central.addLayout(faixa_topo)
        layout_central.addWidget(self.area_narrativa, stretch=1)
        layout_central.addWidget(self.entrada_acao)
        layout_central.addWidget(painel_acoes)
        layout_central.addWidget(self.rotulo_turno)
        layout_central.addWidget(self.rotulo_proxima_acao)
        self.bloco_combate = QFrame()
        self.bloco_combate.setObjectName("painelCombate")
        layout_bloco = QVBoxLayout(self.bloco_combate)
        rotulo_ordem = QLabel("Ordem de iniciativa")
        rotulo_inimigos = QLabel("Inimigos em combate")
        layout_bloco.addWidget(rotulo_ordem)
        layout_bloco.addWidget(self.lista_ordem_turnos)
        layout_bloco.addWidget(rotulo_inimigos)
        layout_bloco.addWidget(self.lista_inimigos)
        layout_bloco.addWidget(self.label_turno_ativo)
        layout_bloco.addWidget(self.label_acao_contextual)
        layout_bloco.addWidget(self.label_legenda)
        layout_central.addWidget(self.bloco_combate)
        layout_central.addWidget(self.rotulo_rolagem)

        conteudo_campanha = QWidget()
        layout_campanha = QHBoxLayout(conteudo_campanha)
        layout_campanha.setContentsMargins(0, 0, 0, 0)
        layout_campanha.setSpacing(8)
        layout_campanha.addWidget(self.painel_lateral)
        layout_campanha.addWidget(self.painel_central, stretch=1)
        layout_campanha.setStretch(0, 0)
        layout_campanha.setStretch(1, 1)
        self.empilhado.addWidget(conteudo_campanha)

        layout_principal.addWidget(self.empilhado)
        self.empilhado.setCurrentIndex(0)

        acao_sair = QAction("Sair", self)
        acao_sair.triggered.connect(self.close)
        self.menuBar().addAction(acao_sair)

    def _atualizar_interface(self) -> None:
        personagem = self.motor_jogo.personagem
        self.rotulo_nome.setText(personagem.nome)
        self.rotulo_classe.setText(f"Classe: {personagem.classe_personagem}")
        self.rotulo_identidade.setText(f"Identidade: {personagem.identidade_arquetipo}")
        self.rotulo_pronome.setText(f"Pronome: {personagem.pronome}")
        self.rotulo_origem.setText(f"Origem: {personagem.origem}")
        self.rotulo_epiteto.setText(f"Epíteto: {personagem.epiteto or '-'}")
        self.rotulo_nivel.setText(f"Nível: {personagem.nivel}")
        self.rotulo_vida.setText(f"Vida: {personagem.pontos_vida_atual} / {personagem.pontos_vida_maximos}")
        self.barra_vida.setMaximum(personagem.pontos_vida_maximos)
        self.barra_vida.setValue(personagem.pontos_vida_atual)
        self.rotulo_experiencia.setText(
            f"Experiência: {personagem.experiencia} / {personagem.experiencia_para_proximo_nivel}"
        )
        self.barra_experiencia.setMaximum(personagem.experiencia_para_proximo_nivel)
        self.barra_experiencia.setValue(personagem.progresso_experiencia)
        self.rotulo_classe_armadura.setText(f"Classe de Armadura: {personagem.classe_armadura}")
        self.rotulo_missao_principal.setText(self._texto_missao_principal())
        self.rotulo_missoes_secundarias.setText(self.motor_jogo.resumo_missoes_secundarias_para_jogador())
        self.rotulo_memoria.setText(self._texto_memoria_persistente())
        self.rotulo_resumo_sessao.setText(self._texto_resumo_sessao())
        self.rotulo_ramificacoes.setText(self._texto_ramificacoes())
        self.rotulo_estado_personagem.setText(self.motor_jogo.resumo_estados_personagem())
        self.lista_inventario.clear()
        for item in personagem.inventario:
            estado = "equipado" if item.equipado else "guardado"
            self.lista_inventario.addItem(f"{item.nome} x{item.quantidade} ({estado})")
        self.lista_ordem_turnos.clear()
        if self.motor_jogo.combate_ativo and self.motor_jogo.ordem_turnos:
            for indice, participante in enumerate(self.motor_jogo.ordem_turnos, start=1):
                marcador = "-> " if indice - 1 == self.motor_jogo.turno_atual else "   "
                nome = "Você" if participante == "jogador" else self._nome_inimigo_por_id(participante)
                self.lista_ordem_turnos.addItem(f"{marcador}{indice}. {nome}")
        else:
            self.lista_ordem_turnos.addItem("Sem combate ativo.")
        self.lista_inimigos.clear()
        if self.motor_jogo.combate_ativo and self.motor_jogo.inimigos_ativos:
            self.lista_inimigos.setVisible(True)
            self.bloco_combate.setVisible(True)
            for inimigo in self.motor_jogo.inimigos_resumidos():
                simbolo = self.motor_jogo.simbolo_do_inimigo(inimigo)
                texto = (
                    f"{simbolo} {inimigo['nome']} - PV {inimigo['pontos_vida']} - CA {inimigo['classe_armadura']} - {inimigo['distancia']}"
                )
                self.lista_inimigos.addItem(texto)
        else:
            self.lista_inimigos.setVisible(False)
            self.bloco_combate.setVisible(False)
        if self.motor_jogo.combate_ativo:
            for indice, inimigo in enumerate(self.motor_jogo.inimigos_resumidos()):
                item = self.lista_inimigos.item(indice)
                if item is not None:
                    item.setForeground(QBrush(QColor(self.motor_jogo.cor_do_inimigo(inimigo))))
        self.area_narrativa.setHtml(self._html_narrativa())
        self._rolar_area_narrativa_para_final()
        self.rotulo_turno.setText(self.motor_jogo.resumo_turno())
        self.label_turno_ativo.setText(self.motor_jogo.resumo_turno())
        self._atualizar_sugestao_ia()
        self._atualizar_botoes_contextuais()
        self._animar_narrativa()
        self._aplicar_destaque_turno()
        self.tela_inicio.preencher_campanhas(self.motor_jogo.banco.listar_campanhas())

    def _atualizar_botoes_contextuais(self) -> None:
        combate_ativo = self.motor_jogo.combate_ativo
        turno_jogador = combate_ativo and self.motor_jogo.turno_em_andamento() == "jogador"
        turno_inimigo = combate_ativo and self.motor_jogo.turno_em_andamento() == "inimigo"

        self.botao_iniciar_combate.setEnabled(not combate_ativo)
        self.botao_atacar_corpo.setEnabled(turno_jogador)
        self.botao_atacar_proximo.setEnabled(turno_jogador)
        self.botao_atacar_distante.setEnabled(turno_jogador)
        self.botao_atacar_longe.setEnabled(turno_jogador)
        self.botao_defender.setEnabled(turno_jogador)
        self.botao_passar_turno.setEnabled(turno_jogador)
        self.botao_encerrar_combate.setEnabled(combate_ativo)
        self.botao_fugir.setEnabled(combate_ativo)

        self.botao_iniciar_combate.setText("Combate em andamento" if combate_ativo else "Iniciar combate")
        self.botao_atacar_corpo.setText("Atacar corpo a corpo" if turno_jogador else "Bloqueado: espera seu turno")
        self.botao_atacar_proximo.setText("Atacar alvo próximo" if turno_jogador else "Bloqueado: espera seu turno")
        self.botao_atacar_distante.setText("Atacar alvo distante" if turno_jogador else "Bloqueado: espera seu turno")
        self.botao_atacar_longe.setText("Atacar fora de alcance" if turno_jogador else "Bloqueado: espera seu turno")
        self.botao_defender.setText("Defender e ganhar vantagem" if turno_jogador else "Bloqueado: espera seu turno")
        self.botao_passar_turno.setText("Passar turno sem ação" if turno_jogador else "Bloqueado: espera seu turno")
        self.botao_encerrar_combate.setText("Encerrar combate" if combate_ativo else "Sem combate")
        self.botao_fugir.setText("Fugir" if combate_ativo else "Sem combate")

        estilo_ativo = (
            "background: #9b6b2b; color: #1a130d; border: 1px solid #f2c97d; "
            "font-weight: bold; padding: 10px 12px;"
        )
        estilo_bloqueado = "background: #2d2419; color: #8e7757; border: 1px solid #5f4a31;"
        for botao in (
            self.botao_atacar_corpo,
            self.botao_atacar_proximo,
            self.botao_atacar_distante,
            self.botao_atacar_longe,
            self.botao_defender,
            self.botao_passar_turno,
        ):
            botao.setStyleSheet(estilo_ativo if botao.isEnabled() else estilo_bloqueado)
        self.botao_iniciar_combate.setStyleSheet(estilo_ativo if not combate_ativo else estilo_bloqueado)
        self.botao_encerrar_combate.setStyleSheet(estilo_ativo if combate_ativo else estilo_bloqueado)
        self.botao_fugir.setStyleSheet(estilo_ativo if combate_ativo else estilo_bloqueado)
        if turno_inimigo:
            self.rotulo_rolagem.setText("O inimigo está agindo...")
        if not combate_ativo:
            self.label_acao_contextual.setText(
                "Ação disponível: narrar livremente, explorar, conversar ou preparar a próxima cena."
            )
        elif turno_jogador:
            self.label_acao_contextual.setText(
                "Seu turno: pode atacar por alcance, defender, passar o turno ou usar fuga estratégica."
            )
        else:
            self.label_acao_contextual.setText(
                "Turno inimigo: aguarde a resolução automática. Os botões do jogador ficam temporariamente bloqueados."
            )

    def _aplicar_destaque_turno(self) -> None:
        if self.motor_jogo.combate_ativo:
            cor_fundo = "#2d2218" if self.motor_jogo.turno_em_andamento() == "jogador" else "#251b14"
            self.label_turno_ativo.setStyleSheet(
                f"padding: 8px; border-radius: 8px; background: {cor_fundo}; color: #f5d38a; font-weight: bold;"
            )
            animacao = QPropertyAnimation(self.label_turno_ativo, b"windowOpacity", self)
            animacao.setDuration(240)
            animacao.setStartValue(0.75)
            animacao.setEndValue(1.0)
            animacao.start()
            self._animacao_turno = animacao
        else:
            self.label_turno_ativo.setStyleSheet("padding: 8px;")

    def _animar_narrativa(self) -> None:
        animacao = QPropertyAnimation(self.area_narrativa, b"windowOpacity", self)
        animacao.setDuration(220)
        animacao.setStartValue(0.8)
        animacao.setEndValue(1.0)
        animacao.setEasingCurve(QEasingCurve.Type.InOutQuad)
        animacao.start()
        self._animacao_atual = animacao

    def _html_narrativa(self) -> str:
        linhas = self.motor_jogo.narrativa or []
        if not linhas:
            return (
                "<div style='color:#d8c8aa; font-style:italic;'>"
                "A história ainda não começou. Sua conversa com o mestre aparecerá aqui."
                "</div>"
            )

        ultimo_jogador = -1
        ultimo_mestre = -1
        for indice, linha in enumerate(linhas):
            if linha.startswith("Jogador:"):
                ultimo_jogador = indice
            elif linha.startswith("Mestre:"):
                ultimo_mestre = indice

        blocos: list[str] = [
            "<div style='font-family:Segoe UI, sans-serif; font-size:13px; line-height:1.45;'>"
        ]
        tipo_anterior = ""
        for indice, linha in enumerate(linhas):
            if linha.startswith("Jogador:"):
                tipo_atual = "Jogador"
            elif linha.startswith("Mestre:"):
                tipo_atual = "Mestre"
            elif linha.startswith("Sistema:"):
                tipo_atual = "Sistema"
            else:
                tipo_atual = "Outro"

            if tipo_atual == "Sistema" and tipo_anterior in {"Jogador", "Mestre"}:
                blocos.append(
                    "<div style='margin:12px 0; display:flex; align-items:center; gap:10px; color:#8d785c;'>"
                    "<div style='flex:1; height:1px; background:linear-gradient(90deg, transparent, #5f4a31, transparent);'></div>"
                    "<div style='font-size:10px; letter-spacing:0.18em; text-transform:uppercase;'>Evento</div>"
                    "<div style='flex:1; height:1px; background:linear-gradient(90deg, transparent, #5f4a31, transparent);'></div>"
                    "</div>"
                )
            elif tipo_anterior == "Sistema" and tipo_atual in {"Jogador", "Mestre"}:
                blocos.append(
                    "<div style='margin:12px 0; display:flex; align-items:center; gap:10px; color:#7b93bb;'>"
                    "<div style='flex:1; height:1px; background:linear-gradient(90deg, transparent, #41577a, transparent);'></div>"
                    "<div style='font-size:10px; letter-spacing:0.18em; text-transform:uppercase;'>Nova cena</div>"
                    "<div style='flex:1; height:1px; background:linear-gradient(90deg, transparent, #41577a, transparent);'></div>"
                    "</div>"
                )

            if linha.startswith("Jogador:"):
                texto = linha.split(":", 1)[1].strip()
                destaque = indice == ultimo_jogador
                sombra = "box-shadow:0 0 0 2px #f2c97d inset;" if destaque else ""
                blocos.append(
                    "<div style='width:100%; text-align:right; margin:10px 0;'>"
                    f"<div style='display:inline-block; max-width:84%; min-width:220px; padding:10px 12px; border-radius:16px 16px 4px 16px; "
                    f"background:#2a1f18; border:1px solid #8c5f2d; {sombra}'>"
                    "<div style='display:flex; align-items:center; justify-content:flex-end; gap:8px; margin-bottom:6px;'>"
                    "<span style='width:24px; height:24px; border-radius:50%; display:inline-flex; align-items:center; "
                    "justify-content:center; background:#c9903d; color:#1a130d; font-weight:800; font-size:12px;'>J</span>"
                    "<span style='font-size:11px; letter-spacing:0.08em; text-transform:uppercase; "
                    "color:#ffd89d; font-weight:700;'>Jogador</span>"
                    "</div>"
                    f"<div style='color:#f7ead4; text-align:left; white-space:normal; word-break:break-word;'>{escape(texto).replace(chr(10), '<br>')}</div>"
                    "</div></div>"
                )
            elif linha.startswith("Mestre:"):
                texto = linha.split(":", 1)[1].strip()
                destaque = indice == ultimo_mestre
                sombra = "box-shadow:0 0 0 2px #7aa0ff inset;" if destaque else ""
                blocos.append(
                    "<div style='width:100%; text-align:left; margin:10px 0;'>"
                    f"<div style='display:inline-block; max-width:84%; min-width:220px; padding:10px 12px; border-radius:16px 16px 16px 4px; "
                    f"background:#171a22; border:1px solid #41577a; {sombra}'>"
                    "<div style='display:flex; align-items:center; gap:8px; margin-bottom:6px;'>"
                    "<span style='width:24px; height:24px; border-radius:50%; display:inline-flex; align-items:center; "
                    "justify-content:center; background:#5f85d6; color:#0f1520; font-weight:800; font-size:12px;'>M</span>"
                    "<span style='font-size:11px; letter-spacing:0.08em; text-transform:uppercase; "
                    "color:#9cc2ff; font-weight:700;'>Mestre</span>"
                    "</div>"
                    f"<div style='color:#e6eefc; white-space:normal; word-break:break-word;'>{escape(texto).replace(chr(10), '<br>')}</div>"
                    "</div></div>"
                )
            elif linha.startswith("Sistema:"):
                texto = linha.split(":", 1)[1].strip()
                blocos.append(
                    "<div style='width:100%; text-align:center; margin:8px 0;'>"
                    "<div style='display:inline-block; max-width:72%; padding:6px 10px; border-radius:999px; "
                    "background:rgba(42, 35, 32, 0.82); border:1px solid rgba(142, 108, 69, 0.65); color:#ccb58d;'>"
                    "<span style='width:18px; height:18px; border-radius:50%; display:inline-flex; align-items:center; "
                    "justify-content:center; background:#8e6c45; color:#1a130d; font-weight:800; font-size:10px; margin-right:8px;'>S</span>"
                    f"<span style='font-size:12px; font-weight:700; color:#e9d7b0;'>Aviso:</span> "
                    f"<span style='font-size:12px;'>{escape(texto).replace(chr(10), '<br>')}</span>"
                    "</div></div>"
                )
            else:
                blocos.append(
                    "<div style='margin:8px 0; padding:10px 12px; border-radius:12px; "
                    "background:#241d16; border:1px solid #5b4330; color:#ead8be;'>"
                    f"{escape(linha).replace(chr(10), '<br>')}"
                    "</div>"
                )
            tipo_anterior = tipo_atual
        blocos.append("</div>")
        return "".join(blocos)

    def _rolar_area_narrativa_para_final(self) -> None:
        cursor = self.area_narrativa.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)
        self.area_narrativa.setTextCursor(cursor)
        self.area_narrativa.ensureCursorVisible()
        barra = self.area_narrativa.verticalScrollBar()
        barra.setValue(barra.maximum())

    def _enviar_acao(self) -> None:
        acao = self.entrada_acao.text().strip()
        if not acao:
            return
        self.rotulo_rolagem.setText("Mestre preparando resposta...")
        resposta = self.motor_jogo.processar_acao(acao)
        self.entrada_acao.clear()
        self._atualizar_interface()
        self.rotulo_rolagem.setText(resposta.get("narracao", ""))

    def _rolar_d20(self) -> None:
        resultado = self.motor_jogo.rolar_d20()
        self.motor_jogo.narrativa.append(f"Sistema: {resultado}")
        self.motor_jogo.salvar()
        self._atualizar_interface()

    def _iniciar_combate(self) -> None:
        mensagem = self.motor_jogo.iniciar_combate()
        self.motor_jogo.narrativa.append(f"Sistema: {mensagem}")
        self._atualizar_interface()

    def _atualizar_sugestao_ia(self) -> None:
        resposta = self.motor_jogo.ultima_resposta_ia or {}
        sugestoes = resposta.get("acoes_sugeridas", [])
        if isinstance(sugestoes, list) and sugestoes:
            self.rotulo_proxima_acao.setText(f"Próxima ação sugerida: {sugestoes[0]}")
        else:
            self.rotulo_proxima_acao.setText("Próxima ação sugerida: aguardando resposta da IA.")

    def _atacar(self, alcance: str) -> None:
        mensagem = self.motor_jogo.atacar_inimigo(alcance)
        self.motor_jogo.narrativa.append(f"Sistema: {mensagem}")
        self._atualizar_interface()

    def _defender(self) -> None:
        mensagem = self.motor_jogo.defender()
        self.motor_jogo.narrativa.append(f"Sistema: {mensagem}")
        self._atualizar_interface()

    def _passar_turno(self) -> None:
        mensagem = self.motor_jogo.passar_turno()
        self.motor_jogo.narrativa.append(f"Sistema: {mensagem}")
        self._atualizar_interface()

    def _encerrar_combate(self) -> None:
        mensagem = self.motor_jogo.encerrar_combate()
        self.motor_jogo.narrativa.append(f"Sistema: {mensagem}")
        self._atualizar_interface()

    def _fugir(self) -> None:
        mensagem = self.motor_jogo.fugir_combate()
        self.motor_jogo.narrativa.append(f"Sistema: {mensagem}")
        self._atualizar_interface()

    def _destacar_vida(self) -> None:
        self.barra_vida.setStyleSheet("QProgressBar::chunk { background: #a63d2c; }")
        QTimer.singleShot(450, self._restaurar_estilo_vida)

    def _restaurar_estilo_vida(self) -> None:
        self.barra_vida.setStyleSheet("")

    def _nome_inimigo_por_id(self, inimigo_id: str) -> str:
        for inimigo in self.motor_jogo.inimigos_resumidos():
            if inimigo["id"] == inimigo_id:
                return inimigo["nome"]
        return "Inimigo"

    def _carregar_campanha_selecionada(self) -> None:
        item = self.tela_inicio.lista_campanhas.currentItem()
        if item is None:
            return
        texto = item.text()
        identificador = texto.split(" - ", 1)[0]
        try:
            campanha_id = int(identificador)
        except ValueError:
            return
        campanha = self.motor_jogo.banco.carregar_campanha(campanha_id)
        if campanha is None:
            return
        self.motor_jogo.campanha_id = campanha_id
        self.motor_jogo.personagem = self.motor_jogo.personagem.de_dict(campanha["personagem"])
        estado = campanha["estado"]
        self.motor_jogo.narrativa = estado.get("narrativa", [])
        self.motor_jogo.historico_combate = estado.get("historico_combate", [])
        self.motor_jogo.historico_mundo = estado.get("historico_mundo", [])
        self.motor_jogo.combate_ativo = estado.get("combate_ativo", False)
        self.motor_jogo.status_combate = estado.get("status_combate", "nenhum")
        self.motor_jogo.ordem_turnos = estado.get("ordem_turnos", [])
        self.motor_jogo.turno_atual = estado.get("turno_atual", 0)
        self.motor_jogo.rodada_atual = estado.get("rodada_atual", 1)
        self.motor_jogo.inimigos_ativos = estado.get("inimigos_ativos", [])
        self.motor_jogo.total_inimigos_no_encontro = estado.get("total_inimigos_no_encontro", len(self.motor_jogo.inimigos_ativos))
        missao_principal = estado.get("missao_principal", self.motor_jogo.missao_principal)
        if isinstance(missao_principal, dict):
            self.motor_jogo.missao_principal = self.motor_jogo._normalizar_missao(missao_principal)
        else:
            self.motor_jogo.missao_principal = self.motor_jogo._normalizar_missao(self.motor_jogo._criar_missao_principal())
        missoes_secundarias = estado.get("missoes_secundarias", self.motor_jogo.missoes_secundarias)
        if isinstance(missoes_secundarias, dict):
            self.motor_jogo.missoes_secundarias = missoes_secundarias
        else:
            self.motor_jogo.missoes_secundarias = self.motor_jogo._criar_missoes_secundarias()
        memoria_persistente = estado.get("memoria_persistente", self.motor_jogo.memoria_persistente)
        if isinstance(memoria_persistente, list):
            self.motor_jogo.memoria_persistente = memoria_persistente
        elif isinstance(memoria_persistente, str) and memoria_persistente.strip():
            self.motor_jogo.memoria_persistente = [memoria_persistente.strip()]
        else:
            self.motor_jogo.memoria_persistente = []
        linha_tempo = estado.get("linha_tempo", self.motor_jogo.linha_tempo)
        self.motor_jogo.linha_tempo = linha_tempo if isinstance(linha_tempo, list) else []
        resumo_sessao = estado.get("resumo_sessao", self.motor_jogo.resumo_sessao)
        self.motor_jogo.resumo_sessao = resumo_sessao if isinstance(resumo_sessao, list) else []
        npcs = estado.get("npcs", self.motor_jogo.npcs)
        if isinstance(npcs, list):
            self.motor_jogo.npcs = npcs
        self._atualizar_interface()
        self.empilhado.setCurrentIndex(1)

    def _abrir_ficha(self) -> None:
        janela = JanelaFichaCompleta(self.motor_jogo, self)
        janela.exec()

    def _abrir_diario(self) -> None:
        janela = JanelaDiarioCampanha(self.motor_jogo, self)
        janela.exec()

    def _nova_campanha(self) -> None:
        dialogo = CriadorPersonagem(self)
        if dialogo.exec() == QDialog.DialogCode.Accepted and dialogo.personagem_criado:
            self.motor_jogo.personagem = dialogo.personagem_criado
            self.motor_jogo.narrativa = [
                "A tempestade cobre Valedouro quando você chega à vila.",
                "Rumores falam de uma capela abandonada e de um sino que toca sozinho na madrugada.",
            ]
            self.motor_jogo.historico_mundo = [
                "Campanha iniciada em Valedouro.",
                "A chuva intensa acompanha a chegada do personagem."
            ]
            self.motor_jogo.memoria_persistente = []
            self.motor_jogo.linha_tempo = [{"tipo": "inicio", "texto": "Nova campanha iniciada.", "impacto": "Início", "npc_id": None, "rodada": 1, "turno": "nenhum"}]
            self.motor_jogo.resumo_sessao = ["Nova campanha iniciada."]
            self.motor_jogo.estado_personagem_combate = []
            self.motor_jogo.npcs = self.motor_jogo._criar_npcs_iniciais()
            self.motor_jogo.missao_principal = self.motor_jogo._normalizar_missao(self.motor_jogo._criar_missao_principal())
            self.motor_jogo.missoes_secundarias = self.motor_jogo._criar_missoes_secundarias()
            self.motor_jogo.salvar()
            self._atualizar_interface()
            self.empilhado.setCurrentIndex(1)

    def _continuar_campanha(self) -> None:
        self._atualizar_interface()
        self.empilhado.setCurrentIndex(1)

    def _gerenciar_campanhas(self) -> None:
        dialogo = JanelaGerenciarCampanhas(self.motor_jogo, self)
        if dialogo.exec() == QDialog.DialogCode.Accepted:
            self._atualizar_interface()

    def _excluir_campanha_selecionada(self) -> None:
        item = self.tela_inicio.lista_campanhas.currentItem()
        if item is None:
            QMessageBox.information(self, "Excluir campanha", "Selecione uma campanha salva primeiro.")
            return
        texto = item.text()
        identificador = texto.split(" - ", 1)[0]
        try:
            campanha_id = int(identificador)
        except ValueError:
            QMessageBox.warning(self, "Excluir campanha", "Não foi possível identificar a campanha selecionada.")
            return
        campanha = self.motor_jogo.banco.carregar_campanha(campanha_id)
        if campanha is None:
            QMessageBox.warning(self, "Excluir campanha", "A campanha selecionada não existe mais.")
            return
        resposta = QMessageBox.question(
            self,
            "Excluir campanha",
            f"Tem certeza que deseja excluir '{campanha['nome']}'?",
        )
        if resposta != QMessageBox.StandardButton.Yes:
            return
        self.motor_jogo.banco.excluir_campanha(campanha_id)
        self.tela_inicio.preencher_campanhas(self.motor_jogo.banco.listar_campanhas())
        QMessageBox.information(self, "Excluir campanha", "Campanha excluída com sucesso.")

    def _mostrar_configuracoes(self) -> None:
        dialogo = JanelaConfiguracoes(self.configuracao, self)
        if dialogo.exec() == QDialog.DialogCode.Accepted:
            self.setWindowTitle(self.configuracao.nome_jogo)
            self.motor_jogo._configurar_mestre()
            self._aplicar_estilo_configuracao()
            self._atualizar_interface()
            QMessageBox.information(
                self,
                "Configurações",
                "Configurações salvas e aplicadas. Se você alterou o tema ou o provedor de IA, a mudança já foi reaplicada na campanha atual.",
            )

    def _voltar_ao_menu_principal(self) -> None:
        self.motor_jogo.salvar()
        self.empilhado.setCurrentIndex(0)

    def _aplicar_estilo_configuracao(self) -> None:
        if self.configuracao.tema_escuro:
            self.setStyleSheet(ESTILO_QSS)
        else:
            claro = ESTILO_QSS.replace("#11110f", "#f2efe8").replace("#1b1815", "#fcfaf5").replace(
                "#231f1b", "#ffffff"
            )
            claro = claro.replace("#e6d7b8", "#3f3224").replace("#f0e1c2", "#4a3c2e")
            self.setStyleSheet(claro)
        fonte = QFont(self.font())
        fonte.setPointSize(self.configuracao.tamanho_fonte)
        self.setFont(fonte)

    def _texto_missao_principal(self) -> str:
        missao = self.motor_jogo.missao_principal
        if isinstance(missao, dict):
            titulo = missao.get("titulo", "Sem missão principal")
            status = missao.get("status", "sem estado")
            etapa = missao.get("etapa", "")
            descricao = missao.get("descricao", "")
            recompensa = missao.get("recompensa", "")
            objetivos = missao.get("objetivos", [])
            linhas = [titulo, f"Status: {status}"]
            if etapa:
                linhas.append(f"Etapa: {etapa}")
            if descricao:
                linhas.append(f"Resumo: {descricao}")
            if isinstance(objetivos, list) and objetivos:
                linhas.append("Objetivos:")
                for objetivo in objetivos:
                    if isinstance(objetivo, str) and objetivo.strip():
                        linhas.append(f"- {objetivo}")
                    elif isinstance(objetivo, dict):
                        texto = objetivo.get("texto", "Objetivo")
                        status_objetivo = objetivo.get("status", "nao_iniciada")
                        linhas.append(f"- {texto} [{status_objetivo}]")
            if recompensa:
                linhas.append(f"Recompensa: {recompensa}")
            return "\n".join(linhas)
        return str(missao)

    def _texto_missoes_secundarias(self) -> str:
        missoes = self.motor_jogo.missoes_secundarias or {}
        if not missoes:
            return "Nenhuma missão secundária registrada."
        linhas: list[str] = []
        # Somente missões já descobertas entram na lateral para evitar spoilers.
        for dados in missoes.values():
            if isinstance(dados, dict):
                if not bool(dados.get("visivel", False)):
                    continue
                titulo = dados.get("titulo", "Missão")
                status = dados.get("status", "sem estado")
                etapa = dados.get("etapa", "")
                recompensa = dados.get("recompensa", "")
                conclusao = dados.get("conclusao", "")
                if etapa:
                    linhas.append(f"{titulo} [{status}] - {etapa}")
                else:
                    linhas.append(f"{titulo} [{status}]")
                if recompensa:
                    linhas.append(f"  Recompensa: {recompensa}")
                if conclusao and status == "concluida":
                    linhas.append(f"  Conclusão: {conclusao}")
        return "\n".join(linhas) if linhas else "Nenhuma missão secundária registrada."

    def _texto_memoria_persistente(self) -> str:
        memoria = self.motor_jogo.memoria_persistente or []
        if not memoria:
            return "Sem memória registrada ainda."
        return "\n".join(memoria[-3:])

    def _texto_resumo_sessao(self) -> str:
        resumo = self.motor_jogo.resumo_sessao or []
        if not resumo:
            return "Sem resumo de sessão ainda."
        return "\n".join(resumo[-5:])

    def _texto_ramificacoes(self) -> str:
        texto = self.motor_jogo.resumo_ramificacoes()
        if not texto:
            return "Nenhuma bifurcação permanente registrada ainda."
        linhas = texto.splitlines()
        if len(linhas) > 4:
            return "\n".join(linhas[:4]) + "\n..."
        return texto
