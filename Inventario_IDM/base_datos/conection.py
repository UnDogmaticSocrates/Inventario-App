import sqlite3
import sys
from pathlib import Path


def obtener_ruta_base_datos():
    if getattr(sys, "frozen", False):
        carpeta_base = Path(sys.executable).parent
    else:
        carpeta_base = Path(__file__).resolve().parent.parent

    return carpeta_base / "inventario.db"


def conectar():
    ruta_db = obtener_ruta_base_datos()

    conexion = sqlite3.connect(str(ruta_db))
    conexion.row_factory = sqlite3.Row
    conexion.execute("PRAGMA foreign_keys = ON")

    return conexion
