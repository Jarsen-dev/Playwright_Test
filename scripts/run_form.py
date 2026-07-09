"""
Paso 5 — Recorre los registros PENDIENTES de SQLite y llena el formulario de
checkout en SauceDemo, uno por uno. Al terminar cada registro con éxito, lo
marca como procesado para NO repetirlo en corridas futuras.

Prueba el control de duplicados: corre este script dos veces seguidas. La
segunda vez no debería quedar ningún pendiente.

Ejecuta:  python scripts/run_form.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src import db
from src.flow_form import procesar_registro
from src.logger import get_logger

log = get_logger()


if __name__ == "__main__":
    db.seed()  # crea la tabla y datos de ejemplo la primera vez
    pendientes = db.obtener_pendientes()

    if not pendientes:
        log.info("No hay registros pendientes. Nada que hacer.")
        sys.exit(0)

    log.info("Registros pendientes: %d", len(pendientes))
    for registro in pendientes:
        try:
            procesar_registro(registro, headless=True)
            db.marcar_procesado(registro["id"])
            log.info(
                "Registro %s procesado (%s %s)",
                registro["id"],
                registro["nombre"],
                registro["apellido"],
            )
        except Exception as e:
            # No cortamos todo el lote por un registro: registramos y seguimos.
            log.error("Registro %s FALLÓ: %s", registro["id"], e)
