"""
Paso 6 — Disparo BAJO DEMANDA con FastAPI.

Expone un endpoint HTTP que llama a la MISMA función descargar_reporte() de
src/report.py. Así la lógica de descarga vive en un solo lugar y se puede
disparar de dos maneras: por HTTP (aquí, "bajo demanda") y por cron (programada).

Por qué FastAPI: es un framework web moderno, rápido de escribir y con
documentación automática (visita /docs en el navegador cuando el servidor corra).

Levanta el servidor:  uvicorn app.main:app --reload
Prueba el endpoint:   curl -X POST http://127.0.0.1:8000/descargar-reporte
Documentación web:    http://127.0.0.1:8000/docs
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fastapi import FastAPI, HTTPException

from src.logger import get_logger
from src.report import descargar_reporte

log = get_logger()
app = FastAPI(title="Playwright Test — Disparo bajo demanda")


@app.get("/")
def salud() -> dict:
    """Endpoint de salud: confirma que el servidor está vivo."""
    return {"estado": "ok", "mensaje": "Usa POST /descargar-reporte para generar un reporte"}


@app.post("/descargar-reporte")
def endpoint_descargar() -> dict:
    """Dispara la descarga del reporte y devuelve dónde quedó guardado."""
    try:
        destino = descargar_reporte(headless=True)
        return {"ok": True, "archivo": destino.name, "ruta": str(destino)}
    except Exception as e:
        log.error("Endpoint /descargar-reporte falló: %s", e)
        # 500 = error del servidor. El detalle también quedó en el log.
        raise HTTPException(status_code=500, detail=str(e))
