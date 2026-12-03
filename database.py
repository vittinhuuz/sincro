"""Conexão com o banco de dados.

- Com a variável DATABASE_URL definida (ex.: Neon), usa PostgreSQL: os dados ficam guardados fora do servidor
  e NÃO são apagados quando o Render reinicia ou "dorme".
- Sem ela, usa SQLite (arquivo sincro.db), ótimo para rodar no seu computador.
O resto do código usa sempre a mesma interface (execute com "?", fetchone, lastrowid...).
"""
import os
import re
import sqlite3
from flask import g

try:
    import psycopg
    ERROS_INTEGRIDADE = (sqlite3.IntegrityError, psycopg.IntegrityError)
except ImportError:  # sem psycopg só dá para usar SQLite
    psycopg = None
    ERROS_INTEGRIDADE = (sqlite3.IntegrityError,)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SEM_ID = {"tentativas_login"}  # tabelas sem coluna "id" (não ganham RETURNING id no Postgres)


def usa_postgres():
    return bool(os.getenv("DATABASE_URL", "").strip())


def caminho_db():
    caminho = os.getenv("DB_PATH", "sincro.db")
    if not os.path.isabs(caminho):
        caminho = os.path.join(BASE_DIR, caminho)
    return caminho


# ---------- adaptador do PostgreSQL com a mesma cara do sqlite3 ----------
class Linha:
    """Linha que aceita row["coluna"], row[0], desempacotamento e dict(row), como o sqlite3.Row."""
    __slots__ = ("_c", "_v")

    def __init__(self, colunas, valores):
        self._c, self._v = colunas, tuple(valores)

    def __getitem__(self, k):
        return self._v[k] if isinstance(k, (int, slice)) else self._v[self._c.index(k)]

    def __iter__(self):
        return iter(self._v)

    def __len__(self):
        return len(self._v)

    def keys(self):
        return list(self._c)


def _traduzir(sql):
    """'?' vira '%s' (e um '%' de verdade, como em LIKE 'ia|%', vira '%%')."""
    return sql.replace("%", "%%").replace("?", "%s")


class _Cursor:
    lastrowid = None

    def __init__(self, cur):
        self._cur = cur
        self._cols = [d.name for d in cur.description] if cur.description else []

    def fetchone(self):
        v = self._cur.fetchone()
        return None if v is None else Linha(self._cols, v)

    def fetchall(self):
        return [Linha(self._cols, v) for v in self._cur.fetchall()]

    def __iter__(self):
        return iter(self.fetchall())


class ConexaoPG:
    def __init__(self, con):
        self._con = con

    def execute(self, sql, params=()):
        cur = self._con.cursor()
        m = re.match(r"\s*INSERT\s+INTO\s+(\w+)", sql, re.I)
        retorna = bool(m) and m.group(1).lower() not in SEM_ID
        cur.execute(_traduzir(sql) + (" RETURNING id" if retorna else ""), params)
        c = _Cursor(cur)
        if retorna:
            c.lastrowid = cur.fetchone()[0]
        return c

    def executemany(self, sql, lista):
        cur = self._con.cursor()
        cur.executemany(_traduzir(sql), list(lista))
        return _Cursor(cur)

    def commit(self):
        self._con.commit()

    def rollback(self):
        self._con.rollback()

    def close(self):
        self._con.close()


def conectar():
    """Abre uma conexão nova (Postgres se houver DATABASE_URL, senão SQLite)."""
    if usa_postgres():
        if psycopg is None:
            raise RuntimeError("DATABASE_URL definida, mas o pacote psycopg não está instalado (pip install -r requirements.txt).")
        return ConexaoPG(psycopg.connect(os.environ["DATABASE_URL"].strip(), connect_timeout=10, prepare_threshold=None))
    con = sqlite3.connect(caminho_db(), timeout=10)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    return con


def get_db():
    """Abre uma conexão por requisição e reaproveita dentro dela."""
    if "db" not in g:
        g.db = conectar()
    return g.db


def fechar_db(_erro=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def criar_tabelas():
    """Cria o que ainda não existe (schema.sql no SQLite, schema_pg.sql no Postgres)."""
    if usa_postgres():
        con = psycopg.connect(os.environ["DATABASE_URL"].strip(), connect_timeout=15)
        with open(os.path.join(BASE_DIR, "schema_pg.sql"), encoding="utf-8") as f:
            con.execute(f.read())
        con.commit()
        con.close()
        return
    conexao = sqlite3.connect(caminho_db())
    with open(os.path.join(BASE_DIR, "schema.sql"), encoding="utf-8") as f:
        conexao.executescript(f.read())
    for coluna in ("token_versao INTEGER NOT NULL DEFAULT 0", "codigo_recuperacao_hash TEXT", "data_nascimento TEXT"):
        try:  # migrações: bancos SQLite criados antes dessas colunas
            conexao.execute(f"ALTER TABLE usuarios ADD COLUMN {coluna}")
        except sqlite3.OperationalError:
            pass
    conexao.commit()
    conexao.close()
