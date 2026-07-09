"""
Paso 1 — Smoke test.

Objetivo: confirmar que Playwright y el navegador funcionan en tu entorno,
ANTES de complicarnos con logins o descargas. Abre una página e imprime su
título. Si esto funciona, el resto es construir sobre una base que ya sirve.

Ejecuta:  python scripts/00_smoke.py
"""
import sys
from pathlib import Path

# Permite importar `config` y `src` aunque ejecutemos el script desde scripts/.
# (Añade la raíz del proyecto al PATH de imports de Python.)
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from playwright.sync_api import sync_playwright

from config import HEADLESS, THE_INTERNET_BASE_URL


def main() -> None:
    with sync_playwright() as p:
        navegador = p.chromium.launch(headless=HEADLESS)
        page = navegador.new_page()
        page.goto(THE_INTERNET_BASE_URL)
        print("Título de la página:", page.title())
        navegador.close()


if __name__ == "__main__":
    main()
