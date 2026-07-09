"""
Logging + captura de pantalla ante error.

Por qué: en automatizaciones que corren solas (cron), NO estás mirando la
pantalla. El log te dice, después, qué pasó en cada corrida (éxito/error), y la
captura de pantalla te muestra CÓMO se veía la página en el momento de fallar,
que suele ser la pista más útil para depurar.

- get_logger():          logger que escribe a consola Y a logs/runs.log.
- guardar_screenshot():  guarda una captura .png en logs/screenshots/.
"""
import logging
from datetime import datetime

from config import LOG_FILE, SCREENSHOTS_DIR, asegurar_directorios


def get_logger(nombre: str = "playwright_test") -> logging.Logger:
    """Devuelve un logger configurado (consola + archivo). Reutilizable."""
    asegurar_directorios()
    logger = logging.getLogger(nombre)

    # Si ya tiene handlers, no los añadimos otra vez (evita logs duplicados
    # cuando varios módulos llaman a get_logger()).
    if logger.handlers:
        return logger

    logger.setLevel(logging.INFO)
    formato = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")

    consola = logging.StreamHandler()
    consola.setFormatter(formato)
    logger.addHandler(consola)

    archivo = logging.FileHandler(LOG_FILE, encoding="utf-8")
    archivo.setFormatter(formato)
    logger.addHandler(archivo)

    return logger


def guardar_screenshot(page, prefijo: str = "error"):
    """
    Guarda una captura de pantalla de `page` con fecha/hora en el nombre y
    devuelve su ruta. `page` es un objeto Page de Playwright.
    """
    asegurar_directorios()
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    ruta = SCREENSHOTS_DIR / f"{prefijo}_{ts}.png"
    page.screenshot(path=str(ruta), full_page=True)
    return ruta
