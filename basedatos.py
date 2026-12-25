# Usa TiDB (MySQL) si existe TIDB_HOST; si no, el archivo SQLite de siempre
import os
import sqlite3
import ssl
from pathlib import Path

BASE = Path(__file__).parent
TIDB = bool(os.environ.get("TIDB_HOST"))

class ConexionTiDB:
    def __init__(self):
        import pymysql
        self.pymysql = pymysql
        self.con = pymysql.connect(
            host=os.environ["TIDB_HOST"].strip(),
            port=int(os.environ.get("TIDB_PORT", 4000)),
            user=os.environ["TIDB_USER"].strip(),
            password=os.environ["TIDB_PASSWORD"].strip(),
            database=os.environ.get("TIDB_DATABASE", "test"),
            ssl=ssl.create_default_context(), charset="utf8mb4",
            cursorclass=pymysql.cursors.DictCursor)

    def execute(self, sql, datos=()):
        sql = sql.replace("INSERT OR IGNORE", "INSERT IGNORE").replace("INSERT OR REPLACE", "REPLACE")
        cursor = self.con.cursor()
        try:
            cursor.execute(sql.replace("?", "%s"), tuple(datos) or None)
        except self.pymysql.IntegrityError as e:
            raise sqlite3.IntegrityError(str(e))
        return cursor

    def close(self):
        if self.con.open:
            self.con.close()

    def __enter__(self):
        return self

    def __exit__(self, tipo, valor, traza):
        self.con.rollback() if tipo else self.con.commit()
        self.close()

def conectar():
    if TIDB:
        return ConexionTiDB()
    con = sqlite3.connect(BASE / "ferreteria.db")
    con.row_factory = sqlite3.Row
    return con

def preparar():
    esquema = (BASE / "schema.sql").read_text(encoding="utf-8")
    if not TIDB:
        with conectar() as con:
            con.executescript(esquema)
        return
    ejemplo = sqlite3.connect(":memory:")
    ejemplo.executescript(esquema)
    with conectar() as con:
        for orden in (BASE / "schema_mysql.sql").read_text(encoding="utf-8").split(";"):
            if orden.strip():
                con.execute(orden)
        if not con.execute("SELECT 1 FROM productos LIMIT 1").fetchone():
            for fila in ejemplo.execute("SELECT id,nombre,categoria,precio FROM productos"):
                con.execute("INSERT IGNORE INTO productos (id,nombre,categoria,precio) VALUES (?,?,?,?)", fila)
            for fila in ejemplo.execute("SELECT producto_id,archivo FROM fotos"):
                con.execute("INSERT IGNORE INTO fotos VALUES (?,?)", fila)
