"""
Login y reutilización de sesión con 'storage state' (sitio: The Internet).

Concepto clave — storage state:
  Iniciamos sesión UNA vez y le pedimos a Playwright que guarde el estado de la
  sesión (cookies + localStorage) en un archivo JSON. Las siguientes corridas
  crean el navegador partiendo de ese estado: ya aparecen logueadas, sin volver
  a teclear credenciales. Esto es más rápido y evita logins repetidos que
  podrían disparar captchas o bloqueos en apps reales.

Selectores: preferimos localizar por ROL/ETIQUETA (get_by_label, get_by_role)
en vez de XPaths frágiles. Son más legibles y resisten mejor cambios de HTML.
"""
from playwright.sync_api import Playwright, sync_playwright

from config import (
    HEADLESS,
    STORAGE_STATE,
    THE_INTERNET_BASE_URL,
    THE_INTERNET_PASSWORD,
    THE_INTERNET_USER,
    asegurar_directorios,
)
from src.logger import get_logger

log = get_logger()


def login_y_guardar_estado(headless: bool | None = None):
    """
    Inicia sesión en The Internet y guarda el storage state en disco.
    Devuelve la ruta del archivo de estado.
    """
    asegurar_directorios()
    headless = HEADLESS if headless is None else headless

    with sync_playwright() as p:
        navegador = p.chromium.launch(headless=headless)
        contexto = navegador.new_context()
        page = contexto.new_page()

        page.goto(f"{THE_INTERNET_BASE_URL}/login")
        page.get_by_label("Username").fill(THE_INTERNET_USER)
        page.get_by_label("Password").fill(THE_INTERNET_PASSWORD)
        page.get_by_role("button", name="Login").click()

        # Esperamos una señal de que el login funcionó: el banner verde de éxito.
        # Playwright espera automáticamente a que aparezca (auto-wait).
        page.wait_for_selector("#flash.success")

        # Guardamos cookies + storage para reutilizar la sesión luego.
        contexto.storage_state(path=str(STORAGE_STATE))
        log.info("Login OK. Estado de sesión guardado en %s", STORAGE_STATE)

        navegador.close()

    return STORAGE_STATE


def nuevo_contexto_autenticado(playwright: Playwright, headless: bool = True):
    """
    Abre un navegador + contexto que YA parte de la sesión guardada.
    Lo reutiliza report.py para no volver a loguearse.

    Devuelve (navegador, contexto). El llamador es responsable de cerrarlos.
    """
    if not STORAGE_STATE.exists():
        raise FileNotFoundError(
            f"No existe {STORAGE_STATE}. Ejecuta primero: python scripts/01_login.py"
        )
    navegador = playwright.chromium.launch(headless=headless)
    contexto = navegador.new_context(storage_state=str(STORAGE_STATE))
    return navegador, contexto
