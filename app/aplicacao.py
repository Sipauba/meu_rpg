from __future__ import annotations

import logging
import sys

from PySide6.QtWidgets import QApplication

from app.configuracao import carregar_configuracao_app
from app.logging_config import configurar_logging
from game.motor_jogo import MotorJogo
from persistence.banco import BancoSQLite
from ui.janela_principal import JanelaPrincipal


def executar_aplicacao() -> None:
    configurar_logging()
    logger = logging.getLogger(__name__)
    logger.info("Inicializando aplicacao")

    aplicativo = QApplication(sys.argv)
    banco = BancoSQLite()
    motor_jogo = MotorJogo(banco)
    configuracao = carregar_configuracao_app()
    janela = JanelaPrincipal(motor_jogo=motor_jogo, configuracao=configuracao)
    janela.show()
    sys.exit(aplicativo.exec())
