"""
Configuración central del proyecto.

Aquí cargamos las variables del archivo .env y definimos TODAS las rutas que el
resto del código va a usar. Tener esto en un solo lugar evita "rutas mágicas"
repartidas por el código: si algo cambia, se cambia una sola vez.

Por qué .env: las credenciales y ajustes NO deben ir escritos en el código
(terminarían en git). Se guardan en un archivo .env local (ignorado por git) y
se leen desde aquí con python-dotenv.
"""
import os
from pathlib import Path

from dotenv import load_dotenv

# Raíz del proyecto = carpeta que contiene este archivo (config.py).
BASE_DIR = Path(__file__).resolve().parent

# Carga el archivo .env (si existe) hacia las variables de entorno del proceso.
# Si no existe, no falla: se usan los valores por defecto definidos más abajo.
load_dotenv(BASE_DIR / ".env")

# --- Carpetas de trabajo (se crean solas con asegurar_directorios()) ---
AUTH_DIR = BASE_DIR / "auth"            # sesión guardada (storage state)
DATA_DIR = BASE_DIR / "data"            # base de datos y descargas
REPORTS_DIR = DATA_DIR / "reports"      # aquí caen los reportes descargados
LOGS_DIR = BASE_DIR / "logs"            # bitácora de corridas
SCREENSHOTS_DIR = LOGS_DIR / "screenshots"  # capturas automáticas ante error

# --- Archivos concretos ---
STORAGE_STATE = AUTH_DIR / "storage_the_internet.json"  # sesión reutilizable
DB_PATH = DATA_DIR / "app.db"                            # base SQLite
LOG_FILE = LOGS_DIR / "runs.log"                         # archivo de log


def _leer_bool(nombre: str, por_defecto: bool) -> bool:
    """Lee una variable de entorno y la interpreta como booleano."""
    valor = os.getenv(nombre, str(por_defecto)).strip().lower()
    return valor in {"1", "true", "yes", "si", "sí", "on"}


# Modo del navegador. headless=True (sin ventana) es lo correcto en un servidor
# o en cron, donde no hay pantalla. En desarrollo se suele usar False para ver
# la ventana. Se puede cambiar aquí o con la variable HEADLESS en .env.
HEADLESS = _leer_bool("HEADLESS", True)

# --- Sitio 1: "The Internet" (login + descarga de archivo) ---
THE_INTERNET_BASE_URL = os.getenv(
    "THE_INTERNET_BASE_URL", "https://the-internet.herokuapp.com"
)
THE_INTERNET_USER = os.getenv("THE_INTERNET_USER", "tomsmith")
THE_INTERNET_PASSWORD = os.getenv("THE_INTERNET_PASSWORD", "SuperSecretPassword!")

# --- Sitio 2: "SauceDemo" (login + formulario de checkout) ---
SAUCEDEMO_BASE_URL = os.getenv("SAUCEDEMO_BASE_URL", "https://www.saucedemo.com")
SAUCEDEMO_USER = os.getenv("SAUCEDEMO_USER", "standard_user")
SAUCEDEMO_PASSWORD = os.getenv("SAUCEDEMO_PASSWORD", "secret_sauce")


def asegurar_directorios() -> None:
    """Crea las carpetas de trabajo si aún no existen (idempotente)."""
    for carpeta in (AUTH_DIR, DATA_DIR, REPORTS_DIR, LOGS_DIR, SCREENSHOTS_DIR):
        carpeta.mkdir(parents=True, exist_ok=True)
