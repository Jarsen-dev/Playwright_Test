"""
Paso 2 — Login y guardado de sesión (storage state).

Por defecto corre en modo HEADED (ventana visible) para que VEAS el login la
primera vez. Genera el archivo auth/storage_the_internet.json que reutilizarán
los demás scripts.

Ejecuta:  python scripts/01_login.py

Nota: en un servidor sin pantalla (o dentro de cron) usarías headless=True.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.auth import login_y_guardar_estado


if __name__ == "__main__":
    # headless=False → ventana visible (ideal mientras aprendes/depuras).
    ruta = login_y_guardar_estado(headless=False)
    print("Sesión guardada en:", ruta)
