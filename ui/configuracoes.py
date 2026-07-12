from __future__ import annotations

from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QDoubleSpinBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QTabWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from app.configuracao import ConfiguracaoApp, salvar_configuracao_app


class JanelaConfiguracoes(QDialog):
    def __init__(self, configuracao: ConfiguracaoApp, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Configurações")
        self.setMinimumWidth(720)
        self.configuracao = configuracao
        self._construir_interface()
        self._carregar_valores()

    def _construir_interface(self) -> None:
        layout = QVBoxLayout(self)
        aviso = QLabel(
            "As alterações são salvas no .env. Algumas opções afetam o jogo na hora; "
            "outras, como tema e fonte, podem ficar mais confortáveis após reabrir a campanha."
        )
        aviso.setWordWrap(True)
        layout.addWidget(aviso)

        self.abas = QTabWidget()
        layout.addWidget(self.abas, stretch=1)

        self._construir_aba_visual()
        self._construir_aba_audio()
        self._construir_aba_jogo()
        self._construir_aba_ia()

        rodape = QHBoxLayout()
        self.botao_cancelar = QPushButton("Cancelar")
        self.botao_padrao = QPushButton("Restaurar padrões")
        self.botao_salvar = QPushButton("Salvar")
        self.botao_cancelar.clicked.connect(self.reject)
        self.botao_padrao.clicked.connect(self._restaurar_padroes)
        self.botao_salvar.clicked.connect(self._salvar)
        rodape.addWidget(self.botao_cancelar)
        rodape.addWidget(self.botao_padrao)
        rodape.addWidget(self.botao_salvar)
        layout.addLayout(rodape)

    def _construir_aba_visual(self) -> None:
        self.aba_visual = QWidget()
        layout = QFormLayout(self.aba_visual)
        self.entrada_nome_jogo = QLineEdit()
        self.caixa_tema_escuro = QCheckBox("Ativar tema escuro")
        self.caixa_animacoes = QCheckBox("Ativar animações")
        self.entrada_tamanho_fonte = QSpinBox()
        self.entrada_tamanho_fonte.setRange(10, 28)
        self.entrada_tamanho_fonte.setSingleStep(1)
        self.entrada_velocidade_texto = QSpinBox()
        self.entrada_velocidade_texto.setRange(20, 300)
        self.entrada_velocidade_texto.setSingleStep(10)
        self.caixa_conteudo_leve = QCheckBox("Conteúdo mais leve")
        self.caixa_detalhamento = QComboBox()
        self.caixa_detalhamento.addItems(["baixo", "normal", "alto"])
        layout.addRow("Nome do jogo", self.entrada_nome_jogo)
        layout.addRow("", self.caixa_tema_escuro)
        layout.addRow("", self.caixa_animacoes)
        layout.addRow("Tamanho da fonte", self.entrada_tamanho_fonte)
        layout.addRow("Velocidade do texto", self.entrada_velocidade_texto)
        layout.addRow("", self.caixa_conteudo_leve)
        layout.addRow("Detalhamento narrativo", self.caixa_detalhamento)
        self.abas.addTab(self.aba_visual, "Visual")

    def _construir_aba_audio(self) -> None:
        self.aba_audio = QWidget()
        layout = QFormLayout(self.aba_audio)
        self.caixa_som = QCheckBox("Ativar som")
        self.entrada_volume_musica = QSpinBox()
        self.entrada_volume_musica.setRange(0, 100)
        self.entrada_volume_efeitos = QSpinBox()
        self.entrada_volume_efeitos.setRange(0, 100)
        layout.addRow("", self.caixa_som)
        layout.addRow("Volume da música", self.entrada_volume_musica)
        layout.addRow("Volume dos efeitos", self.entrada_volume_efeitos)
        self.abas.addTab(self.aba_audio, "Áudio")

    def _construir_aba_jogo(self) -> None:
        self.aba_jogo = QWidget()
        layout = QFormLayout(self.aba_jogo)
        self.caixa_salvamento_auto = QCheckBox("Salvar automaticamente")
        self.caixa_confirmacao_rolagens = QCheckBox("Pedir confirmação antes de rolar")
        self.caixa_modo_dificuldade = QComboBox()
        self.caixa_modo_dificuldade.addItems(["narrativo", "equilibrado", "implacável"])
        self.entrada_limite_contexto = QSpinBox()
        self.entrada_limite_contexto.setRange(4, 40)
        self.caixa_custo_estimado = QLineEdit()
        self.caixa_custo_estimado.setPlaceholderText("Opcional")
        layout.addRow("", self.caixa_salvamento_auto)
        layout.addRow("", self.caixa_confirmacao_rolagens)
        layout.addRow("Modo de dificuldade", self.caixa_modo_dificuldade)
        layout.addRow("Limite de contexto", self.entrada_limite_contexto)
        layout.addRow("Custo estimado da sessão", self.caixa_custo_estimado)
        self.abas.addTab(self.aba_jogo, "Jogo")

    def _construir_aba_ia(self) -> None:
        self.aba_ia = QWidget()
        layout = QFormLayout(self.aba_ia)
        self.caixa_provedor = QComboBox()
        self.caixa_provedor.addItems(["fake", "openai"])
        self.entrada_modelo = QLineEdit()
        self.entrada_url_api = QLineEdit()
        self.entrada_chave_api = QLineEdit()
        self.entrada_chave_api.setEchoMode(QLineEdit.EchoMode.Password)
        self.entrada_temperatura = QDoubleSpinBox()
        self.entrada_temperatura.setRange(0.1, 2.0)
        self.entrada_temperatura.setSingleStep(0.1)
        self.entrada_temperatura.setDecimals(2)
        self.caixa_limite_contexto = QSpinBox()
        self.caixa_limite_contexto.setRange(4, 40)
        self.caixa_limite_contexto.setValue(12)
        layout.addRow("Provedor de IA", self.caixa_provedor)
        layout.addRow("Modelo de IA", self.entrada_modelo)
        layout.addRow("URL da API", self.entrada_url_api)
        layout.addRow("Chave da API", self.entrada_chave_api)
        layout.addRow("Temperatura", self.entrada_temperatura)
        layout.addRow("Limite de contexto", self.caixa_limite_contexto)
        self.abas.addTab(self.aba_ia, "IA")

    def _carregar_valores(self) -> None:
        self.entrada_nome_jogo.setText(self.configuracao.nome_jogo)
        self.caixa_tema_escuro.setChecked(self.configuracao.tema_escuro)
        self.caixa_animacoes.setChecked(self.configuracao.animacoes_ativas)
        self.entrada_tamanho_fonte.setValue(self.configuracao.tamanho_fonte)
        self.entrada_velocidade_texto.setValue(self.configuracao.velocidade_texto)
        self.caixa_conteudo_leve.setChecked(self.configuracao.conteudo_leve)
        indice_detalhamento = self.caixa_detalhamento.findText(self.configuracao.nivel_detalhamento)
        if indice_detalhamento >= 0:
            self.caixa_detalhamento.setCurrentIndex(indice_detalhamento)

        self.caixa_som.setChecked(self.configuracao.som_ativado)
        self.entrada_volume_musica.setValue(self.configuracao.volume_musica)
        self.entrada_volume_efeitos.setValue(self.configuracao.volume_efeitos)

        self.caixa_salvamento_auto.setChecked(self.configuracao.salvamento_automatico)
        self.caixa_confirmacao_rolagens.setChecked(self.configuracao.confirmacao_rolagens)
        indice_dificuldade = self.caixa_modo_dificuldade.findText(self.configuracao.modo_dificuldade)
        if indice_dificuldade >= 0:
            self.caixa_modo_dificuldade.setCurrentIndex(indice_dificuldade)
        self.entrada_limite_contexto.setValue(self.configuracao.limite_contexto)
        self.caixa_custo_estimado.setText(self.configuracao.custo_estimado_sessao)

        indice = self.caixa_provedor.findText(self.configuracao.provedor_ia)
        if indice >= 0:
            self.caixa_provedor.setCurrentIndex(indice)
        self.entrada_modelo.setText(self.configuracao.modelo_ia)
        self.entrada_url_api.setText(self.configuracao.url_api_ia)
        self.entrada_chave_api.setText(self.configuracao.chave_api_ia)
        self.entrada_temperatura.setValue(self.configuracao.temperatura_ia)
        self.caixa_limite_contexto.setValue(self.configuracao.limite_contexto)

    def _restaurar_padroes(self) -> None:
        self.configuracao = ConfiguracaoApp()
        self._carregar_valores()

    def _salvar(self) -> None:
        self.configuracao.nome_jogo = self.entrada_nome_jogo.text().strip() or "Crônicas do Abismo"
        self.configuracao.tema_escuro = self.caixa_tema_escuro.isChecked()
        self.configuracao.animacoes_ativas = self.caixa_animacoes.isChecked()
        self.configuracao.tamanho_fonte = self.entrada_tamanho_fonte.value()
        self.configuracao.velocidade_texto = self.entrada_velocidade_texto.value()
        self.configuracao.conteudo_leve = self.caixa_conteudo_leve.isChecked()
        self.configuracao.nivel_detalhamento = self.caixa_detalhamento.currentText().strip() or "normal"

        self.configuracao.som_ativado = self.caixa_som.isChecked()
        self.configuracao.volume_musica = self.entrada_volume_musica.value()
        self.configuracao.volume_efeitos = self.entrada_volume_efeitos.value()

        self.configuracao.salvamento_automatico = self.caixa_salvamento_auto.isChecked()
        self.configuracao.confirmacao_rolagens = self.caixa_confirmacao_rolagens.isChecked()
        self.configuracao.modo_dificuldade = self.caixa_modo_dificuldade.currentText().strip() or "equilibrado"
        self.configuracao.limite_contexto = self.entrada_limite_contexto.value()
        self.configuracao.custo_estimado_sessao = self.caixa_custo_estimado.text().strip()

        self.configuracao.provedor_ia = self.caixa_provedor.currentText().strip() or "fake"
        self.configuracao.modelo_ia = (self.entrada_modelo.text().strip() or "gpt-5-nano").replace(" ", "-")
        self.configuracao.url_api_ia = self.entrada_url_api.text().strip() or "https://api.openai.com/v1"
        self.configuracao.chave_api_ia = self.entrada_chave_api.text().strip()
        self.configuracao.temperatura_ia = self.entrada_temperatura.value()
        self.configuracao.limite_contexto = self.caixa_limite_contexto.value()

        salvar_configuracao_app(self.configuracao)
        QMessageBox.information(
            self,
            "Configurações salvas",
            "As configurações foram salvas com sucesso e serão aplicadas na próxima atualização do jogo.",
        )
        self.accept()
