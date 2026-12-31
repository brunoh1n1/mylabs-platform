import sqlite3
import threading
from contextlib import contextmanager

from . import config

ESQUEMA = """
CREATE TABLE IF NOT EXISTS usuarios (
  id INTEGER PRIMARY KEY,
  nome TEXT NOT NULL UNIQUE COLLATE NOCASE,
  senha TEXT NOT NULL,
  admin INTEGER NOT NULL DEFAULT 0,
  criado TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS logins (
  token TEXT PRIMARY KEY,
  usuario INTEGER NOT NULL REFERENCES usuarios ON DELETE CASCADE,
  expira INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS progresso (
  usuario INTEGER NOT NULL REFERENCES usuarios ON DELETE CASCADE,
  curso TEXT NOT NULL,
  aula TEXT NOT NULL,
  quando TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (usuario, curso, aula)
);
CREATE TABLE IF NOT EXISTS labs (
  usuario INTEGER PRIMARY KEY REFERENCES usuarios ON DELETE CASCADE,
  sessao TEXT NOT NULL,
  curso TEXT NOT NULL,
  aula TEXT NOT NULL,
  inicio INTEGER NOT NULL,
  expira INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS certificados (
  codigo TEXT PRIMARY KEY,
  usuario INTEGER NOT NULL REFERENCES usuarios ON DELETE CASCADE,
  curso TEXT NOT NULL,
  quando TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE (usuario, curso)
);
CREATE TABLE IF NOT EXISTS pontos (
  usuario INTEGER NOT NULL REFERENCES usuarios ON DELETE CASCADE,
  origem TEXT NOT NULL,
  valor INTEGER NOT NULL,
  dia TEXT NOT NULL,
  UNIQUE (usuario, origem)
);
CREATE INDEX IF NOT EXISTS pontos_dia ON pontos (dia);
CREATE TABLE IF NOT EXISTS medalhas (
  usuario INTEGER NOT NULL REFERENCES usuarios ON DELETE CASCADE,
  chave TEXT NOT NULL,
  quando TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (usuario, chave)
);
CREATE TABLE IF NOT EXISTS solucoes (
  usuario INTEGER NOT NULL REFERENCES usuarios ON DELETE CASCADE,
  curso TEXT NOT NULL,
  aula TEXT NOT NULL,
  tarefa INTEGER NOT NULL,
  PRIMARY KEY (usuario, curso, aula, tarefa)
);
CREATE TABLE IF NOT EXISTS identidades (
  provedor TEXT NOT NULL,
  conta TEXT NOT NULL,
  usuario INTEGER NOT NULL REFERENCES usuarios ON DELETE CASCADE,
  PRIMARY KEY (provedor, conta),
  UNIQUE (provedor, usuario)
);
"""

_trava = threading.RLock()
_con: sqlite3.Connection | None = None


def abrir() -> None:
    global _con
    config.DADOS.mkdir(parents=True, exist_ok=True)
    _con = sqlite3.connect(config.DADOS / "mylabs.db", check_same_thread=False)
    _con.row_factory = sqlite3.Row
    _con.execute("PRAGMA journal_mode=WAL")
    _con.execute("PRAGMA foreign_keys=ON")
    _con.execute("PRAGMA busy_timeout=5000")
    _con.executescript(ESQUEMA)
    colunas = {c["name"] for c in _con.execute("PRAGMA table_info(usuarios)")}
    if "visivel" not in colunas:
        _con.execute("ALTER TABLE usuarios ADD COLUMN visivel INTEGER NOT NULL DEFAULT 1")


def fechar() -> None:
    if _con:
        _con.close()


@contextmanager
def banco():
    """Uma transação por vez: basta para uma única máquina e evita conflito de escrita."""
    with _trava, _con:
        yield _con


def um(sql: str, *args):
    with banco() as b:
        return b.execute(sql, args).fetchone()


def todos(sql: str, *args):
    with banco() as b:
        return b.execute(sql, args).fetchall()


def gravar(sql: str, *args) -> int:
    with banco() as b:
        return b.execute(sql, args).rowcount
