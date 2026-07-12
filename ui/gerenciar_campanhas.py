from __future__ import annotations

import json
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFileDialog,
    QDialog,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPushButton,
    QInputDialog,
    QVBoxLayout,
    QWidget,
)

from game.motor_jogo import MotorJogo


class JanelaGerenciarCampanhas(QDialog):
    def __init__(self, motor_jogo: MotorJogo, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.motor_jogo = motor_jogo
        self.setWindowTitle("Gerenciar Campanhas")
        self.resize(860, 560)
        self._construir_interface()
        self._atualizar_lista()

    def _construir_interface(self) -> None:
        layout = QVBoxLayout(self)
        descricao = QLabel(
            "Aqui você pode abrir uma campanha, criar um novo salvamento a partir dela, exportar para JSON ou importar um arquivo salvo."
        )
        descricao.setWordWrap(True)
        layout.addWidget(descricao)

        self.lista_campanhas = QListWidget()
        self.lista_campanhas.currentItemChanged.connect(self._atualizar_painel_detalhes)
        layout.addWidget(self.lista_campanhas, stretch=1)

        self.rotulo_detalhes = QLabel("Selecione uma campanha para ver os detalhes.")
        self.rotulo_detalhes.setWordWrap(True)
        layout.addWidget(self.rotulo_detalhes)

        botoes = QHBoxLayout()
        self.botao_abrir = QPushButton("Abrir")
        self.botao_duplicar = QPushButton("Salvar como novo slot")
        self.botao_exportar = QPushButton("Exportar JSON")
        self.botao_importar = QPushButton("Importar JSON")
        self.botao_excluir = QPushButton("Excluir")
        self.botao_fechar = QPushButton("Fechar")

        self.botao_abrir.clicked.connect(self._abrir_campanha)
        self.botao_duplicar.clicked.connect(self._duplicar_campanha)
        self.botao_exportar.clicked.connect(self._exportar_campanha)
        self.botao_importar.clicked.connect(self._importar_campanha)
        self.botao_excluir.clicked.connect(self._excluir_campanha)
        self.botao_fechar.clicked.connect(self.accept)

        for botao in [
            self.botao_abrir,
            self.botao_duplicar,
            self.botao_exportar,
            self.botao_importar,
            self.botao_excluir,
            self.botao_fechar,
        ]:
            botoes.addWidget(botao)
        layout.addLayout(botoes)

    def _atualizar_lista(self) -> None:
        self.lista_campanhas.clear()
        campanhas = self.motor_jogo.banco.listar_campanhas()
        for campanha in campanhas:
            personagem = campanha.get("personagem", {})
            estado = campanha.get("estado", {})
            nome_personagem = personagem.get("nome", "Aventureiro")
            classe = personagem.get("classe_personagem", "Sem classe")
            nivel = personagem.get("nivel", 1)
            local = personagem.get("local_atual", "Desconhecido")
            missao = estado.get("missao_principal", {})
            if isinstance(missao, dict):
                missao_texto = f"{missao.get('titulo', 'Sem missão')} [{missao.get('status', 'sem estado')}]"
            else:
                missao_texto = str(missao or "Sem missão")
            texto = (
                f"{campanha.get('id')} | {campanha.get('nome')} | {nome_personagem} | "
                f"{classe} | Nível {nivel} | {local} | {campanha.get('atualizado_em')} | {missao_texto}"
            )
            item = QListWidgetItem(texto)
            item.setData(Qt.ItemDataRole.UserRole, campanha.get("id"))
            self.lista_campanhas.addItem(item)

    def _campanha_selecionada(self) -> dict[str, object] | None:
        item = self.lista_campanhas.currentItem()
        if item is None:
            QMessageBox.information(self, "Campanhas", "Selecione uma campanha primeiro.")
            return None
        campanha_id = item.data(Qt.ItemDataRole.UserRole)
        if not isinstance(campanha_id, int):
            return None
        return self.motor_jogo.banco.carregar_campanha(campanha_id)

    def _atualizar_painel_detalhes(self, *_args) -> None:
        campanha = self._campanha_selecionada()
        if not campanha:
            self.rotulo_detalhes.setText("Selecione uma campanha para ver os detalhes.")
            return
        personagem = campanha.get("personagem", {})
        estado = campanha.get("estado", {})
        resumo = [
            f"Campanha: {campanha.get('nome', '')}",
            f"Personagem: {personagem.get('nome', '')}",
            f"Classe: {personagem.get('classe_personagem', '')}",
            f"Nível: {personagem.get('nivel', 1)}",
            f"Local atual: {personagem.get('local_atual', 'Desconhecido')}",
            f"Último salvamento: {campanha.get('atualizado_em', '')}",
        ]
        missao = estado.get("missao_principal", {})
        if isinstance(missao, dict):
            resumo.append(f"Missão principal: {missao.get('titulo', '')} [{missao.get('status', '')}]")
        resumo.append(f"Resumo da aventura: {(estado.get('resumo_sessao') or ['Sem resumo disponível.'])[-1]}")
        self.rotulo_detalhes.setText("\n".join(resumo))

    def _abrir_campanha(self) -> None:
        campanha = self._campanha_selecionada()
        if not campanha:
            return
        self.motor_jogo.campanha_id = int(campanha["id"])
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
        self.motor_jogo.total_inimigos_no_encontro = estado.get(
            "total_inimigos_no_encontro", len(self.motor_jogo.inimigos_ativos)
        )
        self.motor_jogo.missao_principal = self.motor_jogo._normalizar_missao(
            estado.get("missao_principal", self.motor_jogo.missao_principal)
        )
        self.motor_jogo.missoes_secundarias = estado.get("missoes_secundarias", self.motor_jogo.missoes_secundarias)
        self.motor_jogo.memoria_persistente = estado.get("memoria_persistente", self.motor_jogo.memoria_persistente)
        self.motor_jogo.linha_tempo = estado.get("linha_tempo", self.motor_jogo.linha_tempo)
        self.motor_jogo.resumo_sessao = estado.get("resumo_sessao", self.motor_jogo.resumo_sessao)
        self.motor_jogo.npcs = estado.get("npcs", self.motor_jogo.npcs)
        self.accept()

    def _duplicar_campanha(self) -> None:
        campanha = self._campanha_selecionada()
        if not campanha:
            return
        nome, ok = QInputDialog.getText(
            self,
            "Salvar como novo slot",
            "Nome para o novo salvamento",
            text=f"{campanha.get('nome', 'Campanha')} - Slot 2",
        )
        if not ok or not nome.strip():
            return
        novo_id = self.motor_jogo.banco.salvar_campanha(nome.strip(), campanha["personagem"], campanha["estado"])
        self._atualizar_lista()
        QMessageBox.information(self, "Campanha duplicada", f"Novo slot criado com o identificador {novo_id}.")

    def _exportar_campanha(self) -> None:
        campanha = self._campanha_selecionada()
        if not campanha:
            return
        caminho, _ = QFileDialog.getSaveFileName(self, "Exportar campanha", "campanha.json", "JSON (*.json)")
        if not caminho:
            return
        dados = {
            "nome": campanha.get("nome"),
            "personagem": campanha.get("personagem"),
            "estado": campanha.get("estado"),
            "criado_em": campanha.get("criado_em"),
            "atualizado_em": campanha.get("atualizado_em"),
        }
        Path(caminho).write_text(json.dumps(dados, ensure_ascii=False, indent=2), encoding="utf-8")
        QMessageBox.information(self, "Exportação concluída", "Campanha exportada com sucesso.")

    def _importar_campanha(self) -> None:
        caminho, _ = QFileDialog.getOpenFileName(self, "Importar campanha", "", "JSON (*.json)")
        if not caminho:
            return
        try:
            dados = json.loads(Path(caminho).read_text(encoding="utf-8"))
        except Exception as exc:
            QMessageBox.critical(self, "Importação falhou", f"Não foi possível ler o arquivo:\n{exc}")
            return
        if not isinstance(dados, dict):
            QMessageBox.warning(self, "Importação falhou", "O arquivo não tem o formato esperado.")
            return
        nome = str(dados.get("nome", "Campanha importada"))
        personagem = dados.get("personagem")
        estado = dados.get("estado")
        if not isinstance(personagem, dict) or not isinstance(estado, dict):
            QMessageBox.warning(self, "Importação falhou", "O arquivo precisa conter personagem e estado.")
            return
        novo_id = self.motor_jogo.banco.salvar_campanha(nome, personagem, estado)
        self._atualizar_lista()
        QMessageBox.information(self, "Importação concluída", f"Campanha importada como slot {novo_id}.")

    def _excluir_campanha(self) -> None:
        campanha = self._campanha_selecionada()
        if not campanha:
            return
        resposta = QMessageBox.question(
            self,
            "Excluir campanha",
            f"Tem certeza que deseja excluir '{campanha.get('nome', 'esta campanha')}'?",
        )
        if resposta != QMessageBox.StandardButton.Yes:
            return
        self.motor_jogo.banco.excluir_campanha(int(campanha["id"]))
        self._atualizar_lista()
        self.rotulo_detalhes.setText("Campanha excluída.")
