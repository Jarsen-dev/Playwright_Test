"""
Navegación + llenado de formulario en SauceDemo.

Flujo que automatizamos, por registro:
  1. Login en SauceDemo.
  2. Agregar un producto al carrito e ir al checkout.
  3. LLENAR el formulario (nombre, apellido, código postal) con los datos del
     registro que viene de SQLite.
  4. Continuar y confirmar que avanzó al resumen.

Esto imita "navegar hasta la página correcta e ingresar información proveniente
de una base de datos", que es uno de los objetivos de tu proyecto real.

Nota sobre la sesión: SauceDemo se loguea muy rápido, así que aquí iniciamos
sesión en cada corrida por simplicidad. El patrón de "storage state" (ver
src/auth.py) también se podría aplicar aquí si quisieras evitar el login repetido.
"""
from playwright.sync_api import sync_playwright

from config import (
    HEADLESS,
    SAUCEDEMO_BASE_URL,
    SAUCEDEMO_PASSWORD,
    SAUCEDEMO_USER,
    asegurar_directorios,
)
from src.logger import get_logger, guardar_screenshot

log = get_logger()


def _login(page) -> None:
    """Inicia sesión en SauceDemo y espera a llegar al inventario."""
    page.goto(SAUCEDEMO_BASE_URL)
    page.locator("#user-name").fill(SAUCEDEMO_USER)
    page.locator("#password").fill(SAUCEDEMO_PASSWORD)
    page.locator("#login-button").click()
    page.wait_for_url("**/inventory.html")


def procesar_registro(registro: dict, headless: bool | None = None) -> None:
    """
    Llena el formulario de checkout usando los datos de un `registro`
    (diccionario con claves nombre, apellido, codigo_postal — como los devuelve
    src/db.py). Lanza excepción si algo falla (y deja captura de pantalla).
    """
    asegurar_directorios()
    headless = HEADLESS if headless is None else headless

    with sync_playwright() as p:
        navegador = p.chromium.launch(headless=headless)
        contexto = navegador.new_context()
        page = contexto.new_page()
        try:
            _login(page)

            # Agrega el primer producto y navega carrito → checkout.
            page.get_by_role("button", name="Add to cart").first.click()
            page.locator(".shopping_cart_link").click()
            page.get_by_role("button", name="Checkout").click()

            # --- El formulario que nos interesa: lo llenamos con el registro ---
            page.locator("#first-name").fill(registro["nombre"])
            page.locator("#last-name").fill(registro["apellido"])
            page.locator("#postal-code").fill(registro["codigo_postal"])
            page.get_by_role("button", name="Continue").click()

            # Confirmamos que avanzó al resumen (paso 2 del checkout).
            page.wait_for_url("**/checkout-step-two.html")
        except Exception as e:
            ruta = guardar_screenshot(page, prefijo="error_form")
            log.error("Falló el llenado del formulario: %s | screenshot: %s", e, ruta)
            raise
        finally:
            navegador.close()
