"""
Fuente de datos y control de duplicados con SQLite.

SQLite viene INCLUIDO en Python (módulo `sqlite3`): no hay que instalar ningún
motor de base de datos, todo vive en un archivo (data/app.db). Es perfecto para
aprender el patrón.

Idea del control de duplicados: cada registro tiene una marca `procesado`.
Cuando el script termina de trabajar un registro en la app web, lo marca como
procesado. Si el script se reintenta, o si cron vuelve a correr, solo tomamos
los que siguen pendientes → nunca duplicamos el trabajo en la app.

En tu proyecto real, esta tabla podría venir de un Excel importado o de tu base
de datos corporativa; el patrón "leer pendientes / marcar procesado" es el mismo.
"""
import sqlite3
from datetime import datetime

from config import DB_PATH, asegurar_directorios


def _conectar() -> sqlite3.Connection:
    asegurar_directorios()
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row  # permite leer columnas por nombre (fila["nombre"])
    return con


def crear_tablas() -> None:
    """Crea la tabla `registros` si no existe."""
    con = _conectar()
    try:
        con.execute(
            """
            CREATE TABLE IF NOT EXISTS registros (
                id            INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre        TEXT    NOT NULL,
                apellido      TEXT    NOT NULL,
                codigo_postal TEXT    NOT NULL,
                procesado     INTEGER NOT NULL DEFAULT 0,  -- 0 = pendiente, 1 = hecho
                procesado_en  TEXT                          -- fecha/hora en que se procesó
            )
            """
        )
        con.commit()
    finally:
        con.close()


def seed() -> None:
    """Inserta filas de ejemplo, solo la primera vez (si la tabla está vacía)."""
    crear_tablas()
    con = _conectar()
    try:
        (cantidad,) = con.execute("SELECT COUNT(*) FROM registros").fetchone()
        if cantidad == 0:
            con.executemany(
                "INSERT INTO registros (nombre, apellido, codigo_postal) VALUES (?, ?, ?)",
                [
                    ("Ana", "García", "28001"),
                    ("Luis", "Martínez", "08002"),
                    ("Sofía", "Rodríguez", "41003"),
                ],
            )
            con.commit()
    finally:
        con.close()


def obtener_pendientes() -> list[dict]:
    """Devuelve los registros aún NO procesados, como lista de diccionarios."""
    crear_tablas()
    con = _conectar()
    try:
        filas = con.execute(
            "SELECT * FROM registros WHERE procesado = 0 ORDER BY id"
        ).fetchall()
    finally:
        con.close()
    return [dict(fila) for fila in filas]


def marcar_procesado(registro_id: int) -> None:
    """Marca un registro como procesado, guardando la fecha/hora."""
    con = _conectar()
    try:
        con.execute(
            "UPDATE registros SET procesado = 1, procesado_en = ? WHERE id = ?",
            (datetime.now().isoformat(timespec="seconds"), registro_id),
        )
        con.commit()
    finally:
        con.close()
