from __future__ import annotations

from typing import Any

from PySide6.QtCore import Qt, QSignalBlocker
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QProgressBar,
    QStackedWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from ai.mestre_api import ApiGameMaster
from app.configuracao import carregar_configuracao_app
from game.dados import Personagem
from game.rolagem_dados import rolar_dado


class CriadorPersonagem(QDialog):
    PONTOS_ATRIBUTOS_INICIAIS = 27
    VALOR_MIN_ATRIBUTO = 8
    VALOR_MAX_ATRIBUTO = 15
    CUSTO_ATRIBUTO = {
        8: 0,
        9: 1,
        10: 2,
        11: 3,
        12: 4,
        13: 5,
        14: 7,
        15: 9,
    }

    CLASSES_CLASSICAS = [
        "Bárbaro",
        "Bardo",
        "Bruxo",
        "Clérigo",
        "Druida",
        "Feiticeiro",
        "Guerreiro",
        "Ladino",
        "Mago",
        "Monge",
        "Paladino",
        "Patrulheiro",
    ]

    MODELOS_IDENTIDADE = {
        "Guerreiro da Guarda": {
            "classe": "Guerreiro",
            "pv": 12,
            "ca": 14,
            "prof": ["Armas simples", "Armas marciais", "Armaduras leves"],
            "res": ["Medo de recuar"],
            "atributos": {"forca": 15, "destreza": 12, "constituicao": 14, "inteligencia": 9, "sabedoria": 11, "carisma": 10},
        },
        "Ladina da Névoa": {
            "classe": "Ladina",
            "pv": 10,
            "ca": 13,
            "prof": ["Armas leves", "Furtividade", "Ferramentas de ladrão"],
            "res": ["Sentidos aguçados"],
            "atributos": {"forca": 10, "destreza": 15, "constituicao": 12, "inteligencia": 13, "sabedoria": 11, "carisma": 12},
        },
        "Erudito do Sino": {
            "classe": "Erudito",
            "pv": 9,
            "ca": 11,
            "prof": ["Arcanismo", "História", "Investigação"],
            "res": ["Conhecimento ritual"],
            "atributos": {"forca": 8, "destreza": 11, "constituicao": 11, "inteligencia": 15, "sabedoria": 14, "carisma": 10},
        },
        "Devoto da Capela": {
            "classe": "Devoto",
            "pv": 11,
            "ca": 12,
            "prof": ["Religião", "Intuição", "Medicina"],
            "res": ["Proteção espiritual"],
            "atributos": {"forca": 10, "destreza": 10, "constituicao": 13, "inteligencia": 12, "sabedoria": 15, "carisma": 13},
        },
        "Caçador das Ruínas": {
            "classe": "Caçador",
            "pv": 11,
            "ca": 13,
            "prof": ["Sobrevivência", "Percepção", "Armas simples"],
            "res": ["Resistência à fome"],
            "atributos": {"forca": 12, "destreza": 14, "constituicao": 13, "inteligencia": 10, "sabedoria": 14, "carisma": 9},
        },
        "Viajante Errante": {
            "classe": "Viajante",
            "pv": 10,
            "ca": 12,
            "prof": ["Adaptação", "Lidar com pessoas", "Armas simples"],
            "res": ["Passos leves"],
            "atributos": {"forca": 11, "destreza": 13, "constituicao": 12, "inteligencia": 12, "sabedoria": 12, "carisma": 14},
        },
    }

    MODELOS_ANCESTRALIDADE = {
        "Humano": {"ajustes": {}, "prof": ["Versatilidade humana"], "res": ["Adaptação"], "pv": 0, "ca": 0},
        "Elfo": {"ajustes": {"destreza": 1, "sabedoria": 1}, "prof": ["Percepção aguçada"], "res": ["Transe leve"], "pv": 0, "ca": 1},
        "Anão": {"ajustes": {"constituicao": 2}, "prof": ["Resistência ancestral"], "res": ["Vontade de ferro"], "pv": 2, "ca": 1},
        "Halfling": {"ajustes": {"destreza": 2}, "prof": ["Sortudo"], "res": ["Passos silenciosos"], "pv": 0, "ca": 1},
        "Meio-elfo": {"ajustes": {"carisma": 2}, "prof": ["Versatilidade social"], "res": ["Olhar entre mundos"], "pv": 0, "ca": 0},
        "Meio-orc": {"ajustes": {"forca": 2, "constituicao": 1}, "prof": ["Impulso feroz"], "res": ["Resistir à dor"], "pv": 1, "ca": 0},
        "Tiefling": {"ajustes": {"inteligencia": 1, "carisma": 2}, "prof": ["Resistência infernal"], "res": ["Passo sombrio"], "pv": 0, "ca": 0},
        "Draconato": {"ajustes": {"forca": 1, "carisma": 1}, "prof": ["Presença dracônica"], "res": ["Sopro ancestral"], "pv": 1, "ca": 0},
    }

    MODELOS_ANTECEDENTE = {
        "Nobre em fuga": {"prof": ["Etiqueta", "História"], "res": ["Contato político"]},
        "Acolito": {"prof": ["Religião", "Intuição"], "res": ["Fé inabalável"]},
        "Criminoso": {"prof": ["Furtividade", "Enganação"], "res": ["Rede de contatos"]},
        "Forasteiro": {"prof": ["Sobrevivência", "Natureza"], "res": ["Caminhos secretos"]},
        "Erudito": {"prof": ["Arcanismo", "Investigação"], "res": ["Biblioteca pessoal"]},
        "Soldado": {"prof": ["Atletismo", "Intimidação"], "res": ["Disciplina de campanha"]},
        "Artífice": {"prof": ["Ferramentas", "Investigação"], "res": ["Mãos pacientes"]},
    }

    AUMENTOS_POR_ANCESTRIA = {
        "Humano": 0,
        "Elfo": 1,
        "Anão": 1,
        "Halfling": 0,
        "Meio-elfo": 1,
        "Meio-orc": 1,
        "Tiefling": 0,
        "Draconato": 1,
    }

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Nova Campanha")
        self.setMinimumWidth(720)
        self.personagem_criado: Personagem | None = None
        self._ajustando_atributos = False
        self._construir_interface()
        self._aplicar_modelos()

    def _construir_interface(self) -> None:
        layout = QVBoxLayout(self)
        titulo = QLabel("Criação de personagem em etapas")
        titulo.setWordWrap(True)
        layout.addWidget(titulo)
        self.rotulo_etapa = QLabel()
        self.rotulo_etapa.setWordWrap(True)
        layout.addWidget(self.rotulo_etapa)

        self.painel_etapas = QStackedWidget()
        layout.addWidget(self.painel_etapas, stretch=1)

        self._construir_aba_identidade()
        self._construir_aba_origem()
        self._construir_aba_atributos()
        self._construir_aba_historico()

        rodape = QHBoxLayout()
        self.botao_cancelar = QPushButton("Cancelar")
        self.botao_voltar = QPushButton("Voltar")
        self.botao_proximo = QPushButton("Próximo")
        self.botao_criar = QPushButton("Criar personagem")
        self.botao_cancelar.clicked.connect(self.reject)
        self.botao_voltar.clicked.connect(self._voltar_etapa)
        self.botao_proximo.clicked.connect(self._proxima_etapa)
        self.botao_criar.clicked.connect(self._confirmar)
        rodape.addWidget(self.botao_cancelar)
        rodape.addWidget(self.botao_voltar)
        rodape.addWidget(self.botao_proximo)
        rodape.addWidget(self.botao_criar)
        layout.addLayout(rodape)
        self._atualizar_botoes_navegacao()

    def _construir_aba_identidade(self) -> None:
        self.aba_identidade = QWidget()
        layout = QFormLayout(self.aba_identidade)
        self.entrada_nome = QLineEdit("Aventureiro")
        self.caixa_classe = QComboBox()
        self.caixa_classe.addItems(self.CLASSES_CLASSICAS)
        self.caixa_identidade = QComboBox()
        self.caixa_identidade.addItems(list(self.MODELOS_IDENTIDADE.keys()))
        self.caixa_pronome = QComboBox()
        self.caixa_pronome.addItems(["ele/dele", "ela/dela", "elu/delu", "outro"])
        self.entrada_pronome_custom = QLineEdit()
        self.entrada_pronome_custom.setPlaceholderText("Se escolher outro, escreva aqui")
        layout.addRow("Nome", self.entrada_nome)
        layout.addRow("Classe", self.caixa_classe)
        layout.addRow("Arquétipo", self.caixa_identidade)
        self.rotulo_classe_escolhida = QLabel()
        self.rotulo_classe_escolhida.setWordWrap(True)
        layout.addRow("Classe escolhida", self.rotulo_classe_escolhida)
        layout.addRow("Pronome", self.caixa_pronome)
        layout.addRow("Pronome personalizado", self.entrada_pronome_custom)
        self.painel_etapas.addWidget(self.aba_identidade)
        self.caixa_classe.currentTextChanged.connect(self._aplicar_modelos)
        self.caixa_classe.currentTextChanged.connect(self._atualizar_resumo_classe)
        self.caixa_identidade.currentTextChanged.connect(self._aplicar_modelos)
        self.caixa_pronome.currentTextChanged.connect(self._atualizar_estado_pronome)

    def _construir_aba_origem(self) -> None:
        self.aba_origem = QWidget()
        layout = QFormLayout(self.aba_origem)
        self.caixa_ancestralidade = QComboBox()
        self.caixa_ancestralidade.addItems(list(self.MODELOS_ANCESTRALIDADE.keys()))
        self.caixa_antecedente = QComboBox()
        self.caixa_antecedente.addItems(list(self.MODELOS_ANTECEDENTE.keys()))
        self.caixa_alinhamento = QComboBox()
        self.caixa_alinhamento.addItems(["Leal Bom", "Neutro Bom", "Caótico Bom", "Leal Neutro", "Neutro", "Caótico Neutro", "Leal Mau", "Neutro Mau", "Caótico Mau"])
        self.caixa_origem = QComboBox()
        self.caixa_origem.addItems(["Valedouro", "Estradas do Norte", "Mosteiro das Colinas", "Porto Cinzento", "Bosque Antigo", "Outra terra"])
        self.entrada_epiteto = QLineEdit()
        self.entrada_descricao_fisica = QTextEdit()
        self.entrada_descricao_fisica.setPlaceholderText("Descrição física resumida")
        layout.addRow("Ancestralidade", self.caixa_ancestralidade)
        layout.addRow("Antecedente", self.caixa_antecedente)
        layout.addRow("Alinhamento", self.caixa_alinhamento)
        layout.addRow("Origem", self.caixa_origem)
        layout.addRow("Epíteto", self.entrada_epiteto)
        layout.addRow("Descrição física", self.entrada_descricao_fisica)
        self.painel_etapas.addWidget(self.aba_origem)
        self.caixa_ancestralidade.currentTextChanged.connect(self._aplicar_modelos)
        self.caixa_antecedente.currentTextChanged.connect(self._aplicar_modelos)

    def _construir_aba_atributos(self) -> None:
        self.aba_atributos = QWidget()
        layout = QFormLayout(self.aba_atributos)
        self.rotulo_pontos_atributos = QLabel()
        self.rotulo_pontos_atributos.setWordWrap(True)
        layout.addRow("Limite inicial", self.rotulo_pontos_atributos)
        self.barra_pontos_atributos = QProgressBar()
        self.barra_pontos_atributos.setRange(0, self.PONTOS_ATRIBUTOS_INICIAIS)
        self.barra_pontos_atributos.setValue(0)
        self.barra_pontos_atributos.setFormat("%v / %m pontos gastos")
        layout.addRow("Gasto total", self.barra_pontos_atributos)
        self.entrada_hp = QSpinBox()
        self.entrada_hp.setRange(1, 999)
        self.entrada_ca = QSpinBox()
        self.entrada_ca.setRange(1, 40)
        self.entrada_forca = QSpinBox(); self.entrada_forca.setRange(self.VALOR_MIN_ATRIBUTO, self.VALOR_MAX_ATRIBUTO)
        self.entrada_destreza = QSpinBox(); self.entrada_destreza.setRange(self.VALOR_MIN_ATRIBUTO, self.VALOR_MAX_ATRIBUTO)
        self.entrada_constituicao = QSpinBox(); self.entrada_constituicao.setRange(self.VALOR_MIN_ATRIBUTO, self.VALOR_MAX_ATRIBUTO)
        self.entrada_inteligencia = QSpinBox(); self.entrada_inteligencia.setRange(self.VALOR_MIN_ATRIBUTO, self.VALOR_MAX_ATRIBUTO)
        self.entrada_sabedoria = QSpinBox(); self.entrada_sabedoria.setRange(self.VALOR_MIN_ATRIBUTO, self.VALOR_MAX_ATRIBUTO)
        self.entrada_carisma = QSpinBox(); self.entrada_carisma.setRange(self.VALOR_MIN_ATRIBUTO, self.VALOR_MAX_ATRIBUTO)
        for entrada in (
            self.entrada_forca,
            self.entrada_destreza,
            self.entrada_constituicao,
            self.entrada_inteligencia,
            self.entrada_sabedoria,
            self.entrada_carisma,
        ):
            entrada.setKeyboardTracking(False)
        self.rotulos_custo_atributos = {
            "forca": QLabel(),
            "destreza": QLabel(),
            "constituicao": QLabel(),
            "inteligencia": QLabel(),
            "sabedoria": QLabel(),
            "carisma": QLabel(),
        }
        self.botao_rolar_atributos = QPushButton("Rolar atributos")
        self.botao_rolar_atributos.clicked.connect(self._rolar_atributos)
        self.botao_sugerir_atributos = QPushButton("Sugerir com IA")
        self.botao_sugerir_atributos.clicked.connect(self._sugerir_atributos_com_ia)
        self.botao_aplicar_padroes = QPushButton("Aplicar sugestão")
        self.botao_aplicar_padroes.clicked.connect(self._aplicar_modelos)
        layout.addRow("PV máximos", self.entrada_hp)
        layout.addRow("Classe de Armadura", self.entrada_ca)
        layout.addRow(self._linha_atributo("Força", self.entrada_forca, self.rotulos_custo_atributos["forca"]))
        layout.addRow(self._linha_atributo("Destreza", self.entrada_destreza, self.rotulos_custo_atributos["destreza"]))
        layout.addRow(self._linha_atributo("Constituição", self.entrada_constituicao, self.rotulos_custo_atributos["constituicao"]))
        layout.addRow(self._linha_atributo("Inteligência", self.entrada_inteligencia, self.rotulos_custo_atributos["inteligencia"]))
        layout.addRow(self._linha_atributo("Sabedoria", self.entrada_sabedoria, self.rotulos_custo_atributos["sabedoria"]))
        layout.addRow(self._linha_atributo("Carisma", self.entrada_carisma, self.rotulos_custo_atributos["carisma"]))
        layout.addRow(self.botao_aplicar_padroes, self.botao_rolar_atributos)
        layout.addRow("", self.botao_sugerir_atributos)
        self.painel_etapas.addWidget(self.aba_atributos)
        for entrada in (
            self.entrada_forca,
            self.entrada_destreza,
            self.entrada_constituicao,
            self.entrada_inteligencia,
            self.entrada_sabedoria,
            self.entrada_carisma,
        ):
            entrada.valueChanged.connect(self._on_atributo_alterado)
        self._atualizar_limite_atributos()
        self._atualizar_custos_atributos()

    def _linha_atributo(self, nome: str, entrada: QSpinBox, rotulo_custo: QLabel) -> QWidget:
        contenedor = QWidget()
        linha = QHBoxLayout(contenedor)
        linha.setContentsMargins(0, 0, 0, 0)
        linha.setSpacing(8)
        rotulo = QLabel(nome)
        rotulo.setMinimumWidth(90)
        rotulo.setMaximumWidth(90)
        rotulo_custo.setMinimumWidth(120)
        rotulo_custo.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        linha.addWidget(rotulo)
        linha.addWidget(entrada, stretch=1)
        linha.addWidget(rotulo_custo)
        return contenedor

    def _construir_aba_historico(self) -> None:
        self.aba_historico = QWidget()
        layout = QVBoxLayout(self.aba_historico)
        self.entrada_personalidade = QTextEdit()
        self.entrada_ideal = QLineEdit()
        self.entrada_vinculo = QLineEdit()
        self.entrada_defeito = QLineEdit()
        self.entrada_historia = QTextEdit()
        self.lista_resumo = QListWidget()
        self.botao_preencher_com_ia = QPushButton("Preencher com IA")
        self.botao_preencher_com_ia.clicked.connect(self._preencher_campos_com_ia)
        layout.addWidget(QLabel("Personalidade"))
        layout.addWidget(self.entrada_personalidade)
        layout.addWidget(QLabel("Ideal"))
        layout.addWidget(self.entrada_ideal)
        layout.addWidget(QLabel("Vínculo"))
        layout.addWidget(self.entrada_vinculo)
        layout.addWidget(QLabel("Defeito"))
        layout.addWidget(self.entrada_defeito)
        layout.addWidget(QLabel("Pequena história pessoal"))
        layout.addWidget(self.entrada_historia)
        layout.addWidget(self.botao_preencher_com_ia)
        layout.addWidget(QLabel("Resumo da criação"))
        layout.addWidget(self.lista_resumo)
        self.painel_etapas.addWidget(self.aba_historico)

    def _aplicar_modelos(self, *_args) -> None:
        classe_escolhida = self.caixa_classe.currentText() or "Guerreiro"
        identidade = self.caixa_identidade.currentText()
        ancestralidade = self.caixa_ancestralidade.currentText()
        antecedente = self.caixa_antecedente.currentText()
        modelo_identidade = self.MODELOS_IDENTIDADE.get(identidade, self.MODELOS_IDENTIDADE["Guerreiro da Guarda"])
        modelo_ancestralidade = self.MODELOS_ANCESTRALIDADE.get(ancestralidade, self.MODELOS_ANCESTRALIDADE["Humano"])
        modelo_antecedente = self.MODELOS_ANTECEDENTE.get(antecedente, self.MODELOS_ANTECEDENTE["Forasteiro"])

        base = dict(modelo_identidade["atributos"])
        for atributo, bonus in modelo_ancestralidade["ajustes"].items():
            base[atributo] = base.get(atributo, 10) + bonus
        for entrada, valor in (
            (self.entrada_forca, base.get("forca", 10)),
            (self.entrada_destreza, base.get("destreza", 10)),
            (self.entrada_constituicao, base.get("constituicao", 10)),
            (self.entrada_inteligencia, base.get("inteligencia", 10)),
            (self.entrada_sabedoria, base.get("sabedoria", 10)),
            (self.entrada_carisma, base.get("carisma", 10)),
        ):
            with QSignalBlocker(entrada):
                entrada.setValue(valor)

        with QSignalBlocker(self.entrada_hp):
            self.entrada_hp.setValue(max(1, modelo_identidade["pv"] + modelo_ancestralidade["pv"]))
        with QSignalBlocker(self.entrada_ca):
            self.entrada_ca.setValue(max(1, modelo_identidade["ca"] + modelo_ancestralidade["ca"]))
        self._atualizar_limite_atributos()

        resumo = [
            f"Classe escolhida: {classe_escolhida}",
            f"Arquétipo: {identidade}",
            f"Classe sugerida pelo arquétipo: {modelo_identidade['classe']}",
            f"Ancestralidade: {ancestralidade}",
            f"Antecedente: {antecedente}",
        ]
        if modelo_identidade["prof"] or modelo_ancestralidade["prof"] or modelo_antecedente["prof"]:
            resumo.append("Proficiências sugeridas: " + ", ".join(modelo_identidade["prof"] + modelo_ancestralidade["prof"] + modelo_antecedente["prof"]))
        if modelo_identidade["res"] or modelo_ancestralidade["res"] or modelo_antecedente["res"]:
            resumo.append("Traços/Resistências: " + ", ".join(modelo_identidade["res"] + modelo_ancestralidade["res"] + modelo_antecedente["res"]))
        self.lista_resumo.clear()
        for linha in resumo:
            self.lista_resumo.addItem(linha)
        self._atualizar_estado_pronome()
        self._atualizar_resumo_classe()

    def _atualizar_resumo_classe(self, *_args) -> None:
        classe_escolhida = self.caixa_classe.currentText() or "Guerreiro"
        identidade = self.caixa_identidade.currentText()
        modelo_identidade = self.MODELOS_IDENTIDADE.get(identidade, self.MODELOS_IDENTIDADE["Guerreiro da Guarda"])
        self.rotulo_classe_escolhida.setText(
            f"Você vai jogar como {classe_escolhida}. O arquétipo atual sugere o estilo {modelo_identidade['classe']}. "
            "Se quiser, podemos alinhar os dois para ficar mais coerente com a fantasia do personagem."
        )

    def _atualizar_estado_pronome(self, *_args) -> None:
        self.entrada_pronome_custom.setEnabled(self.caixa_pronome.currentText() == "outro")

    def _rolar_atributos(self) -> None:
        valores = []
        for _ in range(6):
            rolagem = sorted([rolar_dado(6).valor_natural for _ in range(4)], reverse=True)[:3]
            valores.append(sum(rolagem))
        valores.sort(reverse=True)
        com_blocos = (
            self.entrada_forca,
            self.entrada_destreza,
            self.entrada_constituicao,
            self.entrada_inteligencia,
            self.entrada_sabedoria,
            self.entrada_carisma,
        )
        for entrada, valor in zip(com_blocos, valores, strict=True):
            with QSignalBlocker(entrada):
                entrada.setValue(max(self.VALOR_MIN_ATRIBUTO, min(self.VALOR_MAX_ATRIBUTO, valor)))
        self._atualizar_limite_atributos()

    def _custo_atributos(self, valores: dict[str, int] | None = None) -> int:
        valores = valores or {
            "forca": self.entrada_forca.value(),
            "destreza": self.entrada_destreza.value(),
            "constituicao": self.entrada_constituicao.value(),
            "inteligencia": self.entrada_inteligencia.value(),
            "sabedoria": self.entrada_sabedoria.value(),
            "carisma": self.entrada_carisma.value(),
        }
        custo = 0
        for valor in valores.values():
            custo += self.CUSTO_ATRIBUTO.get(valor, 9)
        return custo

    def _atualizar_limite_atributos(self, *_args) -> None:
        if self._ajustando_atributos:
            return
        entradas = {
            "forca": self.entrada_forca,
            "destreza": self.entrada_destreza,
            "constituicao": self.entrada_constituicao,
            "inteligencia": self.entrada_inteligencia,
            "sabedoria": self.entrada_sabedoria,
            "carisma": self.entrada_carisma,
        }
        total_gasto = self._custo_atributos()
        pontos_restantes = max(0, self.PONTOS_ATRIBUTOS_INICIAIS - total_gasto)
        for nome, entrada in entradas.items():
            outros = {chave: widget.value() for chave, widget in entradas.items() if chave != nome}
            custo_outros = self._custo_atributos(outros)
            limite_maximo = self.VALOR_MIN_ATRIBUTO
            for valor in range(self.VALOR_MAX_ATRIBUTO, self.VALOR_MIN_ATRIBUTO - 1, -1):
                if custo_outros + self.CUSTO_ATRIBUTO.get(valor, 9) <= self.PONTOS_ATRIBUTOS_INICIAIS:
                    limite_maximo = valor
                    break
            with QSignalBlocker(entrada):
                entrada.setMinimum(self.VALOR_MIN_ATRIBUTO)
                entrada.setMaximum(limite_maximo)
        self.rotulo_pontos_atributos.setText(
            f"Use até {self.PONTOS_ATRIBUTOS_INICIAIS} pontos. Restam {pontos_restantes}."
        )
        self._atualizar_custos_atributos()

    def _atualizar_custos_atributos(self) -> None:
        custos = {
            "forca": self.CUSTO_ATRIBUTO.get(self.entrada_forca.value(), 9),
            "destreza": self.CUSTO_ATRIBUTO.get(self.entrada_destreza.value(), 9),
            "constituicao": self.CUSTO_ATRIBUTO.get(self.entrada_constituicao.value(), 9),
            "inteligencia": self.CUSTO_ATRIBUTO.get(self.entrada_inteligencia.value(), 9),
            "sabedoria": self.CUSTO_ATRIBUTO.get(self.entrada_sabedoria.value(), 9),
            "carisma": self.CUSTO_ATRIBUTO.get(self.entrada_carisma.value(), 9),
        }
        for atributo, custo in custos.items():
            self.rotulos_custo_atributos[atributo].setText(f"Custo: {custo} ponto{'s' if custo != 1 else ''}")
            estilo = self._estilo_custo_atributo(custo)
            self.rotulos_custo_atributos[atributo].setStyleSheet(estilo)
            self._aplicar_estilo_spinbox(getattr(self, f"entrada_{atributo}"), custo)
        self.barra_pontos_atributos.setValue(min(self.PONTOS_ATRIBUTOS_INICIAIS, sum(custos.values())))
        if self.barra_pontos_atributos.value() >= self.PONTOS_ATRIBUTOS_INICIAIS:
            self.barra_pontos_atributos.setStyleSheet(
                "QProgressBar { background: #241b14; border: 1px solid #8b6b3e; border-radius: 6px; text-align: center; } "
                "QProgressBar::chunk { background: #b85c3f; border-radius: 6px; }"
            )
        elif self.barra_pontos_atributos.value() >= 20:
            self.barra_pontos_atributos.setStyleSheet(
                "QProgressBar { background: #241b14; border: 1px solid #8b6b3e; border-radius: 6px; text-align: center; } "
                "QProgressBar::chunk { background: #d18f2c; border-radius: 6px; }"
            )
        else:
            self.barra_pontos_atributos.setStyleSheet(
                "QProgressBar { background: #241b14; border: 1px solid #8b6b3e; border-radius: 6px; text-align: center; } "
                "QProgressBar::chunk { background: #6f8f43; border-radius: 6px; }"
            )

    def _estilo_custo_atributo(self, custo: int) -> str:
        if custo >= 7:
            cor = "#d96a4f"
        elif custo >= 4:
            cor = "#d8a13a"
        else:
            cor = "#8bbf5a"
        return f"color: {cor}; font-weight: bold;"

    def _aplicar_estilo_spinbox(self, entrada: QSpinBox, custo: int) -> None:
        if custo >= 7:
            borda = "#d96a4f"
        elif custo >= 4:
            borda = "#d8a13a"
        else:
            borda = "#8bbf5a"
        entrada.setStyleSheet(
            f"QSpinBox {{ border: 1px solid {borda}; }}"
        )

    def _on_atributo_alterado(self, *_args) -> None:
        if self._ajustando_atributos:
            return
        valores = {
            "forca": self.entrada_forca.value(),
            "destreza": self.entrada_destreza.value(),
            "constituicao": self.entrada_constituicao.value(),
            "inteligencia": self.entrada_inteligencia.value(),
            "sabedoria": self.entrada_sabedoria.value(),
            "carisma": self.entrada_carisma.value(),
        }
        valores_normalizados = self._normalizar_distribuicao_atributos(valores)
        if valores_normalizados != valores:
            self._ajustando_atributos = True
            try:
                self._aplicar_distribuicao_atributos(valores_normalizados)
            finally:
                self._ajustando_atributos = False
        else:
            self._atualizar_limite_atributos()

    def _aplicar_distribuicao_atributos(self, distribuicao: dict[str, int]) -> None:
        distribuicao = self._normalizar_distribuicao_atributos(distribuicao)
        self._ajustando_atributos = True
        entradas = {
            "forca": self.entrada_forca,
            "destreza": self.entrada_destreza,
            "constituicao": self.entrada_constituicao,
            "inteligencia": self.entrada_inteligencia,
            "sabedoria": self.entrada_sabedoria,
            "carisma": self.entrada_carisma,
        }
        for atributo, entrada in entradas.items():
            valor = int(distribuicao.get(atributo, self.VALOR_MIN_ATRIBUTO))
            valor = max(self.VALOR_MIN_ATRIBUTO, min(self.VALOR_MAX_ATRIBUTO, valor))
            with QSignalBlocker(entrada):
                entrada.setValue(valor)
        self._ajustando_atributos = False
        self._atualizar_limite_atributos()

    def _gerar_fallback_atributos(self) -> dict[str, int]:
        classe = self.caixa_classe.currentText()
        ancestralidade = self.caixa_ancestralidade.currentText()
        ordem_padrao = [15, 14, 13, 12, 10, 8]
        linha = self._prioridades_atributos_classe()
        ajustes = self.MODELOS_ANCESTRALIDADE.get(ancestralidade, self.MODELOS_ANCESTRALIDADE["Humano"]).get("ajustes", {})
        base = dict(zip(linha, ordem_padrao, strict=True))
        for atributo, bonus in ajustes.items():
            base[atributo] = min(self.VALOR_MAX_ATRIBUTO, base.get(atributo, self.VALOR_MIN_ATRIBUTO) + int(bonus))
        base["forca"] = max(self.VALOR_MIN_ATRIBUTO, base.get("forca", 10))
        if classe in {"Guerreiro", "Paladino", "Bárbaro"}:
            base["forca"] = min(self.VALOR_MAX_ATRIBUTO, max(base.get("forca", 10), 15))
        return base

    def _prioridades_atributos_classe(self) -> list[str]:
        classe = self.caixa_classe.currentText()
        prioridades = {
            "Bárbaro": ["forca", "constituicao", "destreza", "sabedoria", "carisma", "inteligencia"],
            "Bardo": ["carisma", "destreza", "constituicao", "inteligencia", "sabedoria", "forca"],
            "Bruxo": ["carisma", "inteligencia", "constituicao", "destreza", "sabedoria", "forca"],
            "Clérigo": ["sabedoria", "constituicao", "carisma", "forca", "destreza", "inteligencia"],
            "Druida": ["sabedoria", "constituicao", "destreza", "inteligencia", "carisma", "forca"],
            "Feiticeiro": ["carisma", "constituicao", "destreza", "sabedoria", "inteligencia", "forca"],
            "Guerreiro": ["forca", "constituicao", "destreza", "sabedoria", "carisma", "inteligencia"],
            "Ladino": ["destreza", "inteligencia", "carisma", "constituicao", "sabedoria", "forca"],
            "Mago": ["inteligencia", "destreza", "constituicao", "sabedoria", "carisma", "forca"],
            "Monge": ["destreza", "sabedoria", "constituicao", "forca", "carisma", "inteligencia"],
            "Paladino": ["forca", "carisma", "constituicao", "sabedoria", "destreza", "inteligencia"],
            "Patrulheiro": ["destreza", "sabedoria", "constituicao", "forca", "inteligencia", "carisma"],
        }
        return prioridades.get(classe, prioridades["Guerreiro"])

    def _normalizar_distribuicao_atributos(self, distribuicao: dict[str, int]) -> dict[str, int]:
        prioridades = self._prioridades_atributos_classe()
        valores = {
            "forca": int(distribuicao.get("forca", self.VALOR_MIN_ATRIBUTO)),
            "destreza": int(distribuicao.get("destreza", self.VALOR_MIN_ATRIBUTO)),
            "constituicao": int(distribuicao.get("constituicao", self.VALOR_MIN_ATRIBUTO)),
            "inteligencia": int(distribuicao.get("inteligencia", self.VALOR_MIN_ATRIBUTO)),
            "sabedoria": int(distribuicao.get("sabedoria", self.VALOR_MIN_ATRIBUTO)),
            "carisma": int(distribuicao.get("carisma", self.VALOR_MIN_ATRIBUTO)),
        }
        for atributo in valores:
            valores[atributo] = max(self.VALOR_MIN_ATRIBUTO, min(self.VALOR_MAX_ATRIBUTO, valores[atributo]))

        def custo_total() -> int:
            return sum(self.CUSTO_ATRIBUTO.get(valor, 9) for valor in valores.values())

        while custo_total() > self.PONTOS_ATRIBUTOS_INICIAIS:
            alterado = False
            for atributo in reversed(prioridades):
                if valores[atributo] > self.VALOR_MIN_ATRIBUTO:
                    valores[atributo] -= 1
                    alterado = True
                    if custo_total() <= self.PONTOS_ATRIBUTOS_INICIAIS:
                        break
            if not alterado:
                break

        return valores

    def _sugerir_atributos_com_ia(self) -> None:
        classe = self.caixa_classe.currentText()
        identidade = self.caixa_identidade.currentText()
        ancestralidade = self.caixa_ancestralidade.currentText()
        antecedente = self.caixa_antecedente.currentText()
        contexto = {
            "classe": classe,
            "arquétipo": identidade,
            "ancestralidade": ancestralidade,
            "antecedente": antecedente,
            "alinhamento": self.caixa_alinhamento.currentText(),
            "origem": self.caixa_origem.currentText(),
            "epíteto": self.entrada_epiteto.text().strip(),
            "descrição_física": self.entrada_descricao_fisica.toPlainText().strip(),
            "personalidade": self.entrada_personalidade.toPlainText().strip(),
            "ideal": self.entrada_ideal.text().strip(),
            "vínculo": self.entrada_vinculo.text().strip(),
            "defeito": self.entrada_defeito.text().strip(),
            "história_pessoal": self.entrada_historia.toPlainText().strip(),
        }
        configuracao = carregar_configuracao_app()
        sugestao: dict[str, Any] = {}
        if configuracao.provedor_ia.lower() == "openai" and configuracao.chave_api_ia.strip():
            try:
                mestre = ApiGameMaster(
                    chave_api=configuracao.chave_api_ia,
                    url_api=configuracao.url_api_ia,
                    modelo=configuracao.modelo_ia,
                    temperatura=configuracao.temperatura_ia,
                    limite_contexto=configuracao.limite_contexto,
                )
                sugestao = mestre.sugerir_atributos_criacao(contexto)
            except Exception:
                sugestao = {}
        atributos = sugestao.get("atributos_sugeridos") if isinstance(sugestao, dict) else {}
        if not isinstance(atributos, dict) or not atributos:
            atributos = self._gerar_fallback_atributos()
        self._aplicar_distribuicao_atributos({chave: int(valor) for chave, valor in atributos.items()})
        explicacao = str(sugestao.get("explicacao", "")).strip() if isinstance(sugestao, dict) else ""
        foco = str(sugestao.get("foco", "")).strip() if isinstance(sugestao, dict) else ""
        mensagem = "Atribuições sugeridas aplicadas."
        if foco:
            mensagem += f"\nFoco: {foco}."
        if explicacao:
            mensagem += f"\n{explicacao}"
        QMessageBox.information(self, "Sugestão de atributos", mensagem)

    def _fallback_campos_personagem(self) -> dict[str, str]:
        classe = self.caixa_classe.currentText()
        identidade = self.caixa_identidade.currentText()
        ancestralidade = self.caixa_ancestralidade.currentText()
        antec = self.caixa_antecedente.currentText()
        base_personalidade = {
            "Bárbaro": "Impulsivo, direto e protetor.",
            "Bardo": "Carismático, curioso e cheio de histórias.",
            "Bruxo": "Reservado, observador e fascinado por pactos.",
            "Clérigo": "Sereno, devoto e atento aos sinais.",
            "Druida": "Calmo, conectado à natureza e às mudanças.",
            "Feiticeiro": "Intenso, emocional e difícil de prever.",
            "Guerreiro": "Pragmático, disciplinado e resistente.",
            "Ladino": "Ágil, desconfiado e sempre atento.",
            "Mago": "Analítico, estudioso e fascinado por segredos.",
            "Monge": "Disciplinado, silencioso e equilibrado.",
            "Paladino": "Honrado, resoluto e guiado por dever.",
            "Patrulheiro": "Vigilante, paciente e acostumado à solidão.",
        }.get(classe, "Adaptável e atento ao mundo ao redor.")
        return {
            "personalidade": f"{base_personalidade} Influenciado pelo arquétipo {identidade} e pela ancestralidade {ancestralidade}.",
            "ideal": "Proteger os inocentes e descobrir a verdade por trás da névoa.",
            "vinculo": f"Tem ligação com {antec.lower()} e com os segredos de Valedouro.",
            "defeito": "Às vezes hesita quando precisa confiar em alguém novo.",
            "historia_pessoal": (
                f"Antes de chegar a Valedouro, o personagem viveu experiências ligadas a {identidade.lower()} "
                f"e aprendeu a sobreviver como {classe.lower()}. Agora procura respostas em meio à névoa."
            ),
        }

    def _preencher_campos_com_ia(self) -> None:
        contexto = {
            "classe": self.caixa_classe.currentText(),
            "arquétipo": self.caixa_identidade.currentText(),
            "ancestralidade": self.caixa_ancestralidade.currentText(),
            "antecedente": self.caixa_antecedente.currentText(),
            "alinhamento": self.caixa_alinhamento.currentText(),
            "origem": self.caixa_origem.currentText(),
            "epíteto": self.entrada_epiteto.text().strip(),
            "descrição_física": self.entrada_descricao_fisica.toPlainText().strip(),
            "personalidade_atual": self.entrada_personalidade.toPlainText().strip(),
            "ideal_atual": self.entrada_ideal.text().strip(),
            "vínculo_atual": self.entrada_vinculo.text().strip(),
            "defeito_atual": self.entrada_defeito.text().strip(),
            "história_atual": self.entrada_historia.toPlainText().strip(),
        }
        configuracao = carregar_configuracao_app()
        sugestao: dict[str, Any] = {}
        if configuracao.provedor_ia.lower() == "openai" and configuracao.chave_api_ia.strip():
            try:
                mestre = ApiGameMaster(
                    chave_api=configuracao.chave_api_ia,
                    url_api=configuracao.url_api_ia,
                    modelo=configuracao.modelo_ia,
                    temperatura=configuracao.temperatura_ia,
                    limite_contexto=configuracao.limite_contexto,
                )
                sugestao = mestre.sugerir_campos_personagem(contexto)
            except Exception:
                sugestao = {}
        if not isinstance(sugestao, dict) or not sugestao:
            sugestao = self._fallback_campos_personagem()

        self.entrada_personalidade.setPlainText(str(sugestao.get("personalidade", "")).strip())
        self.entrada_ideal.setText(str(sugestao.get("ideal", "")).strip())
        self.entrada_vinculo.setText(str(sugestao.get("vinculo", "")).strip())
        self.entrada_defeito.setText(str(sugestao.get("defeito", "")).strip())
        self.entrada_historia.setPlainText(str(sugestao.get("historia_pessoal", "")).strip())
        self._aplicar_modelos()
        explicacao = str(sugestao.get("explicacao", "")).strip()
        QMessageBox.information(
            self,
            "Campos preenchidos",
            explicacao or "Os campos foram preenchidos com sugestões coerentes com o personagem.",
        )

    def _etapa_atual(self) -> int:
        return self.painel_etapas.currentIndex()

    def _proxima_etapa(self) -> None:
        indice = self.painel_etapas.currentIndex()
        if indice < self.painel_etapas.count() - 1:
            self.painel_etapas.setCurrentIndex(indice + 1)
        else:
            self._confirmar()
            return
        self._atualizar_botoes_navegacao()

    def _voltar_etapa(self) -> None:
        indice = self.painel_etapas.currentIndex()
        if indice > 0:
            self.painel_etapas.setCurrentIndex(indice - 1)
        self._atualizar_botoes_navegacao()

    def _atualizar_botoes_navegacao(self) -> None:
        indice = self.painel_etapas.currentIndex()
        total = self.painel_etapas.count()
        self.botao_voltar.setEnabled(indice > 0)
        ultima_etapa = indice == total - 1
        self.rotulo_etapa.setText(f"Etapa {indice + 1} de {total}")
        self.botao_proximo.setEnabled(True)
        self.botao_proximo.setText("Finalizar e criar personagem" if ultima_etapa else "PrÃ³ximo")
        self.botao_proximo.setText("Finalizar e criar personagem" if ultima_etapa else "Próximo")
        self.botao_criar.setVisible(False)

    def _confirmar(self) -> None:
        classe_escolhida = self.caixa_classe.currentText().strip() or "Guerreiro"
        identidade = self.caixa_identidade.currentText()
        ancestralidade = self.caixa_ancestralidade.currentText()
        antecedente = self.caixa_antecedente.currentText()
        modelo_identidade = self.MODELOS_IDENTIDADE.get(identidade, self.MODELOS_IDENTIDADE["Guerreiro da Guarda"])
        modelo_ancestralidade = self.MODELOS_ANCESTRALIDADE.get(ancestralidade, self.MODELOS_ANCESTRALIDADE["Humano"])
        modelo_antecedente = self.MODELOS_ANTECEDENTE.get(antecedente, self.MODELOS_ANTECEDENTE["Forasteiro"])

        pronome = self.caixa_pronome.currentText().strip() or "ele/dele"
        if pronome == "outro":
            pronome = self.entrada_pronome_custom.text().strip() or "ele/dele"

        proficiencias = list(dict.fromkeys(modelo_identidade["prof"] + modelo_ancestralidade["prof"] + modelo_antecedente["prof"]))
        resistencias = list(dict.fromkeys(modelo_identidade["res"] + modelo_ancestralidade["res"] + modelo_antecedente["res"]))
        atributos = {
            "forca": self.entrada_forca.value(),
            "destreza": self.entrada_destreza.value(),
            "constituicao": self.entrada_constituicao.value(),
            "inteligencia": self.entrada_inteligencia.value(),
            "sabedoria": self.entrada_sabedoria.value(),
            "carisma": self.entrada_carisma.value(),
        }
        descricao_fisica = self.entrada_descricao_fisica.toPlainText().strip()
        personalidade = self.entrada_personalidade.toPlainText().strip()
        ideal = self.entrada_ideal.text().strip()
        vinculo = self.entrada_vinculo.text().strip()
        defeito = self.entrada_defeito.text().strip()
        historia_pessoal = self.entrada_historia.toPlainText().strip()

        self.personagem_criado = Personagem(
            nome=self.entrada_nome.text().strip() or "Aventureiro",
            classe_personagem=classe_escolhida,
            identidade_arquetipo=identidade,
            ancestralidade=ancestralidade,
            antecedente=antecedente,
            alinhamento=self.caixa_alinhamento.currentText().strip() or "Neutro",
            pronome=pronome,
            origem=self.caixa_origem.currentText().strip() or "Valedouro",
            epiteto=self.entrada_epiteto.text().strip(),
            descricao_fisica=descricao_fisica,
            personalidade=personalidade,
            ideal=ideal,
            vinculo=vinculo,
            defeito=defeito,
            historia_pessoal=historia_pessoal,
            pontos_vida_atual=self.entrada_hp.value(),
            pontos_vida_maximos=self.entrada_hp.value(),
            classe_armadura=self.entrada_ca.value(),
            moeda_ouro=12,
            proficiencias=proficiencias,
            resistencias=resistencias,
            atributos=atributos,
            anotacoes=[historia_pessoal] if historia_pessoal else [],
        )
        self.accept()


class TelaInicial(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.personagem_criado: Personagem | None = None
        self._construir_interface()

    def _construir_interface(self) -> None:
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        titulo = QLabel("Crônicas do Abismo")
        titulo.setObjectName("tituloPrincipal")
        subtitulo = QLabel("A Névoa de Valedouro")
        subtitulo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(titulo)
        layout.addWidget(subtitulo)

        self.botao_nova = QPushButton("Nova Campanha")
        self.botao_continuar = QPushButton("Continuar Campanha")
        self.botao_gerenciar = QPushButton("Gerenciar Campanhas")
        self.botao_excluir = QPushButton("Excluir Campanha")
        self.botao_configuracoes = QPushButton("Configurações")
        self.botao_sair = QPushButton("Sair")
        for botao in [
            self.botao_nova,
            self.botao_continuar,
            self.botao_gerenciar,
            self.botao_excluir,
            self.botao_configuracoes,
            self.botao_sair,
        ]:
            botao.setMinimumHeight(42)
            layout.addWidget(botao)

        self.lista_campanhas = QListWidget()
        self.lista_campanhas.setMinimumHeight(180)
        layout.addWidget(QLabel("Campanhas salvas"))
        layout.addWidget(self.lista_campanhas)

    def preencher_campanhas(self, campanhas: list[dict[str, object]]) -> None:
        self.lista_campanhas.clear()
        for campanha in campanhas:
            personagem = campanha.get("personagem", {})
            estado = campanha.get("estado", {})
            nome_personagem = personagem.get("nome", "Aventureiro")
            classe_personagem = personagem.get("classe_personagem", "Sem classe")
            nivel = personagem.get("nivel", 1)
            local_atual = personagem.get("local_atual", "Desconhecido")
            missao_principal = estado.get("missao_principal", {})
            if isinstance(missao_principal, dict):
                titulo_missao = missao_principal.get("titulo", "Sem missão")
                status_missao = missao_principal.get("status", "sem estado")
                missao_texto = f"{titulo_missao} [{status_missao}]"
            else:
                missao_texto = str(missao_principal or "Sem missão")
            resumo_sessao = estado.get("resumo_sessao", [])
            resumo_texto = str(resumo_sessao[-1]) if isinstance(resumo_sessao, list) and resumo_sessao else "Sem resumo recente"
            self.lista_campanhas.addItem(
                f"{campanha.get('id')} - {campanha.get('nome')} | {nome_personagem} | {classe_personagem} | "
                f"Nível {nivel} | {local_atual} | {campanha.get('atualizado_em')} | {missao_texto} | {resumo_texto}"
            )
