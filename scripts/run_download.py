"""
Paso 3 — Entrypoint de descarga (ESTO es lo que ejecutará cron).

Corre en HEADLESS (sin ventana) y registra el resultado en el log. Devuelve
código de salida != 0 si falla, para que quede rastro del error en cron.

Ejecuta:  python scripts/run_download.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.logger import get_logger
from src.report import descargar_reporte

log = get_logger()


if __name__ == "__main__":
    try:
        destino = descargar_reporte(headless=True)
        log.info("Corrida OK. Archivo: %s", destino)
    except Exception as e:
        log.error("Corrida FALLIDA: %s", e)
        sys.exit(1)  # código != 0 → señal de error para cron / el sistema
