from __future__ import annotations

import json
import logging
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

from app.configuracao import CAMINHO_BANCO, PASTA_DADOS

logger = logging.getLogger(__name__)


class BancoSQLite:
    def __init__(self, caminho_banco: Path | None = None) -> None:
        self.caminho_banco = caminho_banco or CAMINHO_BANCO
        PASTA_DADOS.mkdir(parents=True, exist_ok=True)
        self._criar_schema()

    @contextmanager
    def conectar(self) -> Iterator[sqlite3.Connection]:
        conexao = sqlite3.connect(self.caminho_banco)
        conexao.row_factory = sqlite3.Row
        try:
            yield conexao
            conexao.commit()
        except Exception:
            conexao.rollback()
            raise
        finally:
            conexao.close()

    def _criar_schema(self) -> None:
        with self.conectar() as conexao:
            cursor = conexao.cursor()
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS campanhas (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nome TEXT NOT NULL,
                    personagem_json TEXT NOT NULL,
                    estado_json TEXT NOT NULL,
                    criado_em TEXT DEFAULT CURRENT_TIMESTAMP,
                    atualizado_em TEXT DEFAULT CURRENT_TIMESTAMP
                )
                """
            )

    def salvar_campanha(self, nome: str, personagem: dict[str, Any], estado: dict[str, Any]) -> int:
        with self.conectar() as conexao:
            cursor = conexao.cursor()
            cursor.execute(
                """
                INSERT INTO campanhas (nome, personagem_json, estado_json)
                VALUES (?, ?, ?)
                """,
                (nome, json.dumps(personagem, ensure_ascii=False), json.dumps(estado, ensure_ascii=False)),
            )
            return int(cursor.lastrowid)

    def atualizar_campanha(self, campanha_id: int, personagem: dict[str, Any], estado: dict[str, Any]) -> None:
        with self.conectar() as conexao:
            conexao.execute(
                """
                UPDATE campanhas
                SET personagem_json = ?, estado_json = ?, atualizado_em = CURRENT_TIMESTAMP
                WHERE id = ?
                """,
                (json.dumps(personagem, ensure_ascii=False), json.dumps(estado, ensure_ascii=False), campanha_id),
            )

    def listar_campanhas(self) -> list[dict[str, Any]]:
        with self.conectar() as conexao:
            linhas = conexao.execute(
                "SELECT id, nome, personagem_json, estado_json, criado_em, atualizado_em FROM campanhas ORDER BY atualizado_em DESC"
            ).fetchall()
        campanhas: list[dict[str, Any]] = []
        for linha in linhas:
            campanhas.append(
                {
                    "id": linha["id"],
                    "nome": linha["nome"],
                    "personagem": json.loads(linha["personagem_json"]),
                    "estado": json.loads(linha["estado_json"]),
                    "criado_em": linha["criado_em"],
                    "atualizado_em": linha["atualizado_em"],
                }
            )
        return campanhas

    def carregar_campanha(self, campanha_id: int) -> dict[str, Any] | None:
        with self.conectar() as conexao:
            linha = conexao.execute(
                "SELECT id, nome, personagem_json, estado_json, criado_em, atualizado_em FROM campanhas WHERE id = ?",
                (campanha_id,),
            ).fetchone()
        if linha is None:
            return None
        return {
            "id": linha["id"],
            "nome": linha["nome"],
            "personagem": json.loads(linha["personagem_json"]),
            "estado": json.loads(linha["estado_json"]),
            "criado_em": linha["criado_em"],
            "atualizado_em": linha["atualizado_em"],
        }

    def excluir_campanha(self, campanha_id: int) -> None:
        with self.conectar() as conexao:
            conexao.execute("DELETE FROM campanhas WHERE id = ?", (campanha_id,))
