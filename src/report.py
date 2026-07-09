"""
Función REUTILIZABLE para descargar el 'reporte'.

En 'The Internet' usamos la página /download, que lista archivos descargables
(hace las veces del "reporte que la app ya genera" en tu caso real).

Manejo de descargas en Playwright: NO se descarga leyendo la URL a mano. Se
"escucha" el evento `download` que dispara el navegador al hacer clic, con
`page.expect_download()`. Playwright espera a que la descarga ocurra y nos da un
objeto `download` con el que guardamos el archivo donde queramos.

La MISMA función se dispara de dos formas (sin duplicar lógica):
  - scripts/run_download.py  → lo que ejecuta cron (programado).
  - app/main.py              → endpoint FastAPI (bajo demanda).
"""
from datetime import datetime

from playwright.sync_api import sync_playwright

from config import HEADLESS, REPORTS_DIR, THE_INTERNET_BASE_URL, asegurar_directorios
from src.auth import nuevo_contexto_autenticado
from src.logger import get_logger, guardar_screenshot

log = get_logger()


def descargar_reporte(headless: bool | None = None):
    """
    Descarga el primer archivo disponible en la página /download y devuelve la
    ruta local donde quedó guardado. Requiere haber ejecutado antes el login
    (scripts/01_login.py) para tener la sesión guardada.
    """
    asegurar_directorios()
    headless = HEADLESS if headless is None else headless

    with sync_playwright() as p:
        navegador, contexto = nuevo_contexto_autenticado(p, headless=headless)
        page = contexto.new_page()
        try:
            page.goto(f"{THE_INTERNET_BASE_URL}/download")

            # Tomamos el primer enlace de descarga de la lista.
            primer_enlace = page.locator("div.example a").first
            nombre_original = primer_enlace.inner_text().strip()

            # expect_download() espera a que se dispare la descarga tras el clic.
            with page.expect_download() as info_descarga:
                primer_enlace.click()
            descarga = info_descarga.value

            # Nombre final con timestamp para no sobrescribir corridas anteriores
            # y llevar así un histórico de reportes.
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            nombre_archivo = descarga.suggested_filename or nombre_original
            destino = REPORTS_DIR / f"{ts}_{nombre_archivo}"
            descarga.save_as(str(destino))

            log.info("Reporte descargado: %s", destino)
            return destino
        except Exception as e:
            # Ante cualquier fallo: captura de pantalla + log, y relanzamos el
            # error para que el llamador (cron/FastAPI) también se entere.
            ruta = guardar_screenshot(page, prefijo="error_descarga")
            log.error("Falló la descarga: %s | screenshot: %s", e, ruta)
            raise
        finally:
            navegador.close()
