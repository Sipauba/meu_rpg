from __future__ import annotations

from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QListWidget,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QTabWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from game.dados import Personagem
from game.regras import PERICIAS_POR_ATRIBUTO, calcular_pericia
from game.motor_jogo import MotorJogo


def _modificador_formatado(valor: int) -> str:
    return f"{valor:+d}"


class JanelaFichaCompleta(QDialog):
    def __init__(self, motor_jogo: MotorJogo, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.motor_jogo = motor_jogo
        self.setWindowTitle("Ficha Completa")
        self.resize(920, 680)
        self._construir_interface()
        self._atualizar_tudo()

    def _construir_interface(self) -> None:
        layout = QVBoxLayout(self)
        self.abas = QTabWidget()
        layout.addWidget(self.abas)

        self._construir_aba_resumo()
        self._construir_aba_combate()
        self._construir_aba_inventario()
        self._construir_aba_habilidades()
        self._construir_aba_magias()
        self._construir_aba_historia()

    def _construir_aba_resumo(self) -> None:
        self.aba_resumo = QWidget()
        layout = QVBoxLayout(self.aba_resumo)

        bloco_identidade = QFormLayout()
        self.rotulo_nome = QLabel()
        self.rotulo_classe = QLabel()
        self.rotulo_identidade = QLabel()
        self.rotulo_pronome = QLabel()
        self.rotulo_origem = QLabel()
        self.rotulo_epiteto = QLabel()
        self.rotulo_nivel = QLabel()
        self.rotulo_local = QLabel()
        bloco_identidade.addRow("Nome", self.rotulo_nome)
        bloco_identidade.addRow("Classe", self.rotulo_classe)
        bloco_identidade.addRow("Identidade", self.rotulo_identidade)
        bloco_identidade.addRow("Pronome", self.rotulo_pronome)
        bloco_identidade.addRow("Origem", self.rotulo_origem)
        bloco_identidade.addRow("Epíteto", self.rotulo_epiteto)
        bloco_identidade.addRow("Nível", self.rotulo_nivel)
        bloco_identidade.addRow("Local atual", self.rotulo_local)
        layout.addLayout(bloco_identidade)

        bloco_atributos = QFormLayout()
        self.rotulo_forca = QLabel()
        self.rotulo_destreza = QLabel()
        self.rotulo_constituicao = QLabel()
        self.rotulo_inteligencia = QLabel()
        self.rotulo_sabedoria = QLabel()
        self.rotulo_carisma = QLabel()
        self.rotulo_forca_mod = QLabel()
        self.rotulo_destreza_mod = QLabel()
        self.rotulo_constituicao_mod = QLabel()
        self.rotulo_inteligencia_mod = QLabel()
        self.rotulo_sabedoria_mod = QLabel()
        self.rotulo_carisma_mod = QLabel()
        bloco_atributos.addRow("Força", self.rotulo_forca)
        bloco_atributos.addRow("Modificador de Força", self.rotulo_forca_mod)
        bloco_atributos.addRow("Destreza", self.rotulo_destreza)
        bloco_atributos.addRow("Modificador de Destreza", self.rotulo_destreza_mod)
        bloco_atributos.addRow("Constituição", self.rotulo_constituicao)
        bloco_atributos.addRow("Modificador de Constituição", self.rotulo_constituicao_mod)
        bloco_atributos.addRow("Inteligência", self.rotulo_inteligencia)
        bloco_atributos.addRow("Modificador de Inteligência", self.rotulo_inteligencia_mod)
        bloco_atributos.addRow("Sabedoria", self.rotulo_sabedoria)
        bloco_atributos.addRow("Modificador de Sabedoria", self.rotulo_sabedoria_mod)
        bloco_atributos.addRow("Carisma", self.rotulo_carisma)
        bloco_atributos.addRow("Modificador de Carisma", self.rotulo_carisma_mod)
        layout.addLayout(bloco_atributos)
        self.abas.addTab(self.aba_resumo, "Resumo")

    def _construir_aba_combate(self) -> None:
        self.aba_combate = QWidget()
        layout = QVBoxLayout(self.aba_combate)

        self.progresso_vida = QProgressBar()
        self.progresso_experiencia = QProgressBar()
        self.rotulo_pv = QLabel()
        self.rotulo_xp = QLabel()
        self.rotulo_ca = QLabel()
        self.rotulo_iniciativa = QLabel()
        self.rotulo_ouro = QLabel()
        self.rotulo_mod_destreza = QLabel()
        self.rotulo_percepcao_passiva = QLabel()
        self.rotulo_bonus_proficiencia = QLabel()
        self.lista_proficiencias = QListWidget()
        self.lista_resistencias = QListWidget()
        self.lista_combate = QListWidget()

        layout.addWidget(QLabel("Pontos de Vida"))
        layout.addWidget(self.progresso_vida)
        layout.addWidget(self.rotulo_pv)
        layout.addWidget(QLabel("Experiência"))
        layout.addWidget(self.progresso_experiencia)
        layout.addWidget(self.rotulo_xp)

        formulario = QFormLayout()
        formulario.addRow("Classe de Armadura", self.rotulo_ca)
        formulario.addRow("Iniciativa", self.rotulo_iniciativa)
        formulario.addRow("Modificador de Destreza", self.rotulo_mod_destreza)
        formulario.addRow("Percepção passiva", self.rotulo_percepcao_passiva)
        formulario.addRow("Bônus de proficiência", self.rotulo_bonus_proficiencia)
        formulario.addRow("Moedas de ouro", self.rotulo_ouro)
        layout.addLayout(formulario)

        layout.addWidget(QLabel("Proficiências"))
        layout.addWidget(self.lista_proficiencias)
        layout.addWidget(QLabel("Resistências"))
        layout.addWidget(self.lista_resistencias)

        grupo_rolagens = QGroupBox("Rolagens rápidas")
        layout_rolagens = QVBoxLayout(grupo_rolagens)
        self.rotulo_rolagens = QLabel(
            "Clique em uma perícia abaixo para usar direto. O botão 'Teste livre' permite escolher a dificuldade."
        )
        self.rotulo_rolagens.setWordWrap(True)
        layout_rolagens.addWidget(self.rotulo_rolagens)
        layout.addWidget(grupo_rolagens)

        layout.addWidget(QLabel("Registro de combate"))
        layout.addWidget(self.lista_combate)
        self.abas.addTab(self.aba_combate, "Combate")

    def _construir_aba_inventario(self) -> None:
        self.aba_inventario = QWidget()
        layout = QVBoxLayout(self.aba_inventario)
        self.lista_inventario = QListWidget()
        layout.addWidget(self.lista_inventario)

        botoes = QHBoxLayout()
        self.botao_adicionar = QPushButton("Adicionar")
        self.botao_editar = QPushButton("Editar")
        self.botao_remover = QPushButton("Remover")
        self.botao_equipar = QPushButton("Equipar")
        self.botao_desequipar = QPushButton("Desequipar")
        self.botao_usar = QPushButton("Usar")
        self.botao_fechar = QPushButton("Fechar")

        self.botao_adicionar.clicked.connect(self._adicionar_item)
        self.botao_editar.clicked.connect(self._editar_item)
        self.botao_remover.clicked.connect(self._remover_item)
        self.botao_equipar.clicked.connect(self._equipar_item)
        self.botao_desequipar.clicked.connect(self._desequipar_item)
        self.botao_usar.clicked.connect(self._usar_item)
        self.botao_fechar.clicked.connect(self.accept)

        for botao in [
            self.botao_adicionar,
            self.botao_editar,
            self.botao_remover,
            self.botao_equipar,
            self.botao_desequipar,
            self.botao_usar,
            self.botao_fechar,
        ]:
            botoes.addWidget(botao)
        layout.addLayout(botoes)

        self.botoes_pericias: list[QPushButton] = []
        grade_pericias = QHBoxLayout()
        self.botao_pericia_salvaguarda = QPushButton("Teste livre")
        self.botao_pericia_salvaguarda.clicked.connect(self._rolar_pericia)
        grade_pericias.addWidget(self.botao_pericia_salvaguarda)
        for pericia in self._lista_pericias_disponiveis():
            botao = QPushButton(self._nome_amigavel_pericia(pericia))
            botao.clicked.connect(lambda _=False, p=pericia: self._rolar_pericia_direta(p))
            self.botoes_pericias.append(botao)
            grade_pericias.addWidget(botao)
        layout.addLayout(grade_pericias)
        self.abas.addTab(self.aba_inventario, "Inventário")

    def _construir_aba_habilidades(self) -> None:
        self.aba_habilidades = QWidget()
        layout = QVBoxLayout(self.aba_habilidades)
        self.campo_habilidades = QTextEdit()
        self.campo_habilidades.setReadOnly(True)
        self.campo_habilidades.setPlainText(
            "Atributos, resistências, proficiências e habilidades específicas serão detalhadas nesta área."
        )
        layout.addWidget(self.campo_habilidades)
        self.abas.addTab(self.aba_habilidades, "Habilidades")

    def _construir_aba_magias(self) -> None:
        self.aba_magias = QWidget()
        layout = QVBoxLayout(self.aba_magias)
        layout.addWidget(QLabel("Área reservada para truques, magias conhecidas, espaços e conjuração."))
        self.abas.addTab(self.aba_magias, "Magias")

    def _construir_aba_historia(self) -> None:
        self.aba_historia = QWidget()
        layout = QVBoxLayout(self.aba_historia)
        self.rotulo_personalidade = QLabel()
        self.rotulo_ideal = QLabel()
        self.rotulo_vinculo = QLabel()
        self.rotulo_defeito = QLabel()
        self.rotulo_ancestralidade = QLabel()
        self.campo_anotacoes = QTextEdit()
        self.campo_anotacoes.setReadOnly(True)
        self.campo_anotacoes.setPlaceholderText("Anotações do jogador e decisões importantes aparecerão aqui.")
        layout.addWidget(QLabel("Personalidade"))
        layout.addWidget(self.rotulo_personalidade)
        layout.addWidget(QLabel("Ideal"))
        layout.addWidget(self.rotulo_ideal)
        layout.addWidget(QLabel("Vínculo"))
        layout.addWidget(self.rotulo_vinculo)
        layout.addWidget(QLabel("Defeito"))
        layout.addWidget(self.rotulo_defeito)
        layout.addWidget(QLabel("Ancestralidade"))
        layout.addWidget(self.rotulo_ancestralidade)
        filtros = QHBoxLayout()
        self.caixa_filtro_sessao = QComboBox()
        self.caixa_filtro_missao = QComboBox()
        self.caixa_filtro_npc = QComboBox()
        self.botao_filtrar_diario = QPushButton("Filtrar diário")
        self.botao_filtrar_diario.clicked.connect(self._atualizar_diario_filtrado)
        filtros.addWidget(QLabel("Sessão"))
        filtros.addWidget(self.caixa_filtro_sessao)
        filtros.addWidget(QLabel("Missão"))
        filtros.addWidget(self.caixa_filtro_missao)
        filtros.addWidget(QLabel("NPC"))
        filtros.addWidget(self.caixa_filtro_npc)
        filtros.addWidget(self.botao_filtrar_diario)
        layout.addLayout(filtros)
        self.rotulo_resumo_sessao = QLabel()
        self.rotulo_resumo_sessao.setWordWrap(True)
        self.rotulo_ramificacoes = QLabel()
        self.rotulo_ramificacoes.setWordWrap(True)
        layout.addWidget(QLabel("Resumo da sessão"))
        layout.addWidget(self.rotulo_resumo_sessao)
        layout.addWidget(QLabel("Bifurcações permanentes"))
        layout.addWidget(self.rotulo_ramificacoes)
        self.lista_linha_tempo = QListWidget()
        self.lista_npcs = QListWidget()
        layout.addWidget(QLabel("Linha do tempo"))
        layout.addWidget(self.lista_linha_tempo)
        layout.addWidget(QLabel("NPCs e estado"))
        layout.addWidget(self.lista_npcs)
        self.campo_historia = QTextEdit()
        self.campo_historia.setReadOnly(True)
        layout.addWidget(self.campo_historia)
        layout.addWidget(QLabel("Anotações do personagem"))
        layout.addWidget(self.campo_anotacoes)
        self.abas.addTab(self.aba_historia, "História")

    def _atualizar_tudo(self) -> None:
        personagem = self.motor_jogo.personagem
        atributos = personagem.atributos

        self.rotulo_nome.setText(personagem.nome)
        self.rotulo_classe.setText(personagem.classe_personagem)
        self.rotulo_identidade.setText(personagem.identidade_arquetipo)
        self.rotulo_pronome.setText(personagem.pronome)
        self.rotulo_origem.setText(personagem.origem)
        self.rotulo_epiteto.setText(personagem.epiteto or "-")
        self.rotulo_nivel.setText(str(personagem.nivel))
        self.rotulo_local.setText(personagem.local_atual)
        self.rotulo_personalidade.setText(personagem.personalidade or "Sem personalidade registrada.")
        self.rotulo_ideal.setText(personagem.ideal or "Sem ideal registrado.")
        self.rotulo_vinculo.setText(personagem.vinculo or "Sem vínculo registrado.")
        self.rotulo_defeito.setText(personagem.defeito or "Sem defeito registrado.")
        self.rotulo_ancestralidade.setText(personagem.ancestralidade or "Sem ancestralidade registrada.")

        self.rotulo_forca.setText(str(atributos.get("forca", 10)))
        self.rotulo_destreza.setText(str(atributos.get("destreza", 10)))
        self.rotulo_constituicao.setText(str(atributos.get("constituicao", 10)))
        self.rotulo_inteligencia.setText(str(atributos.get("inteligencia", 10)))
        self.rotulo_sabedoria.setText(str(atributos.get("sabedoria", 10)))
        self.rotulo_carisma.setText(str(atributos.get("carisma", 10)))

        self.rotulo_forca_mod.setText(_modificador_formatado(personagem.modificador("forca")))
        self.rotulo_destreza_mod.setText(_modificador_formatado(personagem.modificador("destreza")))
        self.rotulo_constituicao_mod.setText(_modificador_formatado(personagem.modificador("constituicao")))
        self.rotulo_inteligencia_mod.setText(_modificador_formatado(personagem.modificador("inteligencia")))
        self.rotulo_sabedoria_mod.setText(_modificador_formatado(personagem.modificador("sabedoria")))
        self.rotulo_carisma_mod.setText(_modificador_formatado(personagem.modificador("carisma")))

        self.progresso_vida.setMaximum(personagem.pontos_vida_maximos)
        self.progresso_vida.setValue(personagem.pontos_vida_atual)
        self.progresso_experiencia.setMaximum(personagem.experiencia_para_proximo_nivel)
        self.progresso_experiencia.setValue(personagem.progresso_experiencia)
        self.rotulo_pv.setText(
            f"{personagem.pontos_vida_atual} / {personagem.pontos_vida_maximos} pontos de vida"
        )
        self.rotulo_xp.setText(
            f"{personagem.experiencia} / {personagem.experiencia_para_proximo_nivel} pontos de experiência"
        )
        self.rotulo_ca.setText(str(personagem.classe_armadura))
        self.rotulo_iniciativa.setText(_modificador_formatado(personagem.modificador("destreza")))
        self.rotulo_mod_destreza.setText(_modificador_formatado(personagem.modificador("destreza")))
        self.rotulo_percepcao_passiva.setText(str(personagem.percepcao_passiva))
        self.rotulo_bonus_proficiencia.setText(_modificador_formatado(personagem.bonus_proficiencia))
        self.rotulo_ouro.setText(str(personagem.moeda_ouro))

        self.lista_inventario.clear()
        for indice, item in enumerate(personagem.inventario):
            estado = "equipado" if item.equipado else "guardado"
            descricao = f" - {item.descricao}" if item.descricao else ""
            self.lista_inventario.addItem(f"{indice + 1}. {item.nome} x{item.quantidade} ({estado}){descricao}")

        self.lista_combate.clear()
        historico = self.motor_jogo.historico_combate or [
            "Sem registros de combate ainda. A primeira batalha aparecerá aqui."
        ]
        for entrada in historico[-30:]:
            self.lista_combate.addItem(entrada)

        self.lista_proficiencias.clear()
        if personagem.proficiencias:
            for proficiencia in personagem.proficiencias:
                self.lista_proficiencias.addItem(proficiencia)
        else:
            self.lista_proficiencias.addItem("Nenhuma proficiência registrada.")

        self.lista_resistencias.clear()
        if personagem.resistencias:
            for resistencia in personagem.resistencias:
                self.lista_resistencias.addItem(resistencia)
        else:
            self.lista_resistencias.addItem("Nenhuma resistência registrada.")

        self.campo_historia.setPlainText(
            "\n".join(self.motor_jogo.historico_mundo[-40:]) or "A história da campanha será registrada aqui."
        )
        self.campo_anotacoes.setPlainText(
            "\n".join(personagem.anotacoes) or "Nenhuma anotação registrada."
        )
        self.rotulo_resumo_sessao.setText(
            "\n".join(self.motor_jogo.resumo_sessao[-5:]) or "Sem resumo de sessão ainda."
        )
        self.rotulo_ramificacoes.setText(self.motor_jogo.resumo_ramificacoes() or "Nenhuma bifurcação permanente registrada ainda.")
        self._carregar_filtros_diario()
        self._atualizar_diario_filtrado()

    def _carregar_filtros_diario(self) -> None:
        self.caixa_filtro_sessao.blockSignals(True)
        self.caixa_filtro_missao.blockSignals(True)
        self.caixa_filtro_npc.blockSignals(True)
        self.caixa_filtro_sessao.clear()
        self.caixa_filtro_missao.clear()
        self.caixa_filtro_npc.clear()
        self.caixa_filtro_sessao.addItem("Todas as sessões", None)
        for sessao in self.motor_jogo.diario_sessoes:
            if isinstance(sessao, dict):
                self.caixa_filtro_sessao.addItem(sessao.get("titulo", "Sessão"), sessao.get("id"))
        self.caixa_filtro_missao.addItem("Todas as missões", None)
        missao = self.motor_jogo.missao_principal
        if isinstance(missao, dict):
            self.caixa_filtro_missao.addItem(missao.get("titulo", "Missão principal"), missao.get("id"))
        for dados in self.motor_jogo.missoes_secundarias.values():
            if isinstance(dados, dict):
                if not bool(dados.get("visivel", False)):
                    continue
                self.caixa_filtro_missao.addItem(dados.get("titulo", "Missão"), dados.get("id"))
        self.caixa_filtro_npc.addItem("Todos os NPCs", None)
        for npc in self.motor_jogo.npcs:
            if isinstance(npc, dict):
                self.caixa_filtro_npc.addItem(npc.get("nome", "NPC"), npc.get("id"))
        self.caixa_filtro_sessao.blockSignals(False)
        self.caixa_filtro_missao.blockSignals(False)
        self.caixa_filtro_npc.blockSignals(False)

    def _atualizar_diario_filtrado(self) -> None:
        sessao_id = self.caixa_filtro_sessao.currentData()
        missao_id = self.caixa_filtro_missao.currentData()
        npc_id = self.caixa_filtro_npc.currentData()
        entradas = self.motor_jogo.obter_entradas_diario(
            sessao_id if isinstance(sessao_id, str) else None,
            missao_id if isinstance(missao_id, str) else None,
            npc_id if isinstance(npc_id, str) else None,
        )
        self.lista_linha_tempo.clear()
        if not entradas:
            self.lista_linha_tempo.addItem("Nenhuma entrada encontrada para este filtro.")
        else:
            for entrada in entradas[-30:]:
                texto = entrada.get("texto", "")
                impacto = entrada.get("impacto", "")
                rodada = entrada.get("rodada", "?")
                self.lista_linha_tempo.addItem(f"R{rodada}: {texto} [{impacto}]")
        self.lista_npcs.clear()
        for npc in self.motor_jogo.npcs:
            if isinstance(npc, dict):
                nome = npc.get("nome", "NPC")
                humor = npc.get("humor", "sem humor")
                relacao = npc.get("relacao", 0)
                estado = npc.get("estado", "normal")
                comportamento = npc.get("comportamento", "neutro")
                self.lista_npcs.addItem(
                    f"{nome} | humor: {humor} | relação: {relacao} | estado: {estado} | comportamento: {comportamento}"
                )

    def _item_selecionado(self) -> int:
        indice = self.lista_inventario.currentRow()
        if indice < 0:
            QMessageBox.information(self, "Inventário", "Selecione um item primeiro.")
            return -1
        return indice

    def _adicionar_item(self) -> None:
        nome, ok_nome = QInputDialog.getText(self, "Adicionar item", "Nome do item")
        if not ok_nome or not nome.strip():
            return
        quantidade, ok_quantidade = QInputDialog.getInt(self, "Adicionar item", "Quantidade", 1, 1, 999)
        if not ok_quantidade:
            return
        descricao, ok_descricao = QInputDialog.getText(self, "Adicionar item", "Descrição")
        if not ok_descricao:
            return
        self.motor_jogo.adicionar_item(nome.strip(), quantidade, descricao.strip())
        self._atualizar_tudo()

    def _editar_item(self) -> None:
        indice = self._item_selecionado()
        if indice < 0:
            return
        item = self.motor_jogo.personagem.inventario[indice]
        nome, ok_nome = QInputDialog.getText(self, "Editar item", "Nome do item", text=item.nome)
        if not ok_nome or not nome.strip():
            return
        quantidade, ok_quantidade = QInputDialog.getInt(self, "Editar item", "Quantidade", item.quantidade, 1, 999)
        if not ok_quantidade:
            return
        descricao, ok_descricao = QInputDialog.getText(self, "Editar item", "Descrição", text=item.descricao)
        if not ok_descricao:
            return
        self.motor_jogo.atualizar_item(indice, nome.strip(), quantidade, descricao.strip())
        self._atualizar_tudo()

    def _rolar_pericia(self) -> None:
        personagem = self.motor_jogo.personagem
        pericias = personagem.proficiencias or []
        pericia, ok_pericia = QInputDialog.getText(self, "Teste livre", "Qual perícia você quer usar?")
        if not ok_pericia or not pericia.strip():
            return
        dificuldade, ok_dificuldade = QInputDialog.getInt(self, "Teste livre", "Dificuldade do teste", 10, 1, 40)
        if not ok_dificuldade:
            return
        resultado = calcular_pericia(personagem.atributos, pericia.strip().lower(), personagem.nivel, pericias, dificuldade)
        QMessageBox.information(
            self,
            "Resultado do teste",
            f"{resultado.texto}\nDificuldade: {resultado.dificuldade}\nSucesso: {'sim' if resultado.sucesso else 'não'}\n{resultado.efeito_narrativo}",
        )

    def _rolar_pericia_direta(self, pericia: str) -> None:
        resultado = calcular_pericia(
            self.motor_jogo.personagem.atributos,
            pericia,
            self.motor_jogo.personagem.nivel,
            self.motor_jogo.personagem.proficiencias,
            10,
        )
        QMessageBox.information(self, "Perícia", f"{resultado.texto}\n{resultado.efeito_narrativo}")

    def _lista_pericias_disponiveis(self) -> list[str]:
        pericias: list[str] = []
        for itens in PERICIAS_POR_ATRIBUTO.values():
            pericias.extend(itens)
        return pericias

    def _nome_amigavel_pericia(self, pericia: str) -> str:
        mapa = {
            "acrobacia": "Acrobacia",
            "arcanismo": "Arcanismo",
            "atletismo": "Atletismo",
            "atuacao": "Atuação",
            "blefar": "Blefar",
            "furtividade": "Furtividade",
            "historia": "História",
            "intimidacao": "Intimidação",
            "intuicao": "Intuição",
            "investigacao": "Investigação",
            "lidar_com_animais": "Lidar com animais",
            "medicina": "Medicina",
            "natureza": "Natureza",
            "percepcao": "Percepção",
            "persuasao": "Persuasão",
            "religiao": "Religião",
            "sobrevivencia": "Sobrevivência",
            "prestidigitacao": "Prestidigitação",
        }
        return mapa.get(pericia, pericia.replace("_", " ").title())

    def _remover_item(self) -> None:
        indice = self._item_selecionado()
        if indice < 0:
            return
        self.motor_jogo.remover_item(indice)
        self._atualizar_tudo()

    def _equipar_item(self) -> None:
        indice = self._item_selecionado()
        if indice < 0:
            return
        self.motor_jogo.equipar_item(indice)
        self._atualizar_tudo()

    def _desequipar_item(self) -> None:
        indice = self._item_selecionado()
        if indice < 0:
            return
        self.motor_jogo.desequipar_item(indice)
        self._atualizar_tudo()

    def _usar_item(self) -> None:
        indice = self._item_selecionado()
        if indice < 0:
            return
        mensagem = self.motor_jogo.usar_item(indice)
        QMessageBox.information(self, "Usar item", mensagem)
        self._atualizar_tudo()
