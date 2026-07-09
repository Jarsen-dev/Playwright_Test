# Playwright + Cron — Proyecto de práctica (test educativo)

Este repositorio es un **test para aprender** los mecanismos que necesita una
automatización web real con [Playwright](https://playwright.dev/python/) y
`cron`, **antes** de aplicarlos a una app interna. Practicamos sobre dos sitios
públicos pensados justo para esto:

- **The Internet** (`the-internet.herokuapp.com`) → login + **descarga** de archivo.
- **SauceDemo** (`www.saucedemo.com`) → login + **llenado de formulario**.

Cada pieza está comentada explicando el **porqué**, no solo el qué.

> ℹ️ Los sitios de práctica son públicos y sus credenciales están documentadas.
> Aun así, las manejamos vía `.env` para practicar el patrón correcto: **las
> credenciales nunca van escritas en el código**.

---

## ¿Qué vas a aprender aquí?

| Mecanismo | Dónde | Por qué importa en tu proyecto real |
|---|---|---|
| Lanzar un navegador y leer una página | `scripts/00_smoke.py` | Confirmar que el entorno sirve |
| Login automático | `src/auth.py` | Entrar solo a la app |
| **Storage state** (reusar sesión) | `src/auth.py` | No loguearse en cada corrida |
| Descargar un archivo | `src/report.py` | Bajar el reporte que la app genera |
| Leer datos + evitar duplicados | `src/db.py` (SQLite) | Ingresar datos sin repetir trabajo |
| Llenar formularios con esos datos | `src/flow_form.py` | Cargar información en la app |
| Logging + captura ante error | `src/logger.py` | Saber qué pasó sin mirar la pantalla |
| Disparo **bajo demanda** (HTTP) | `app/main.py` (FastAPI) | Ejecutar desde un backend |
| Disparo **programado** | `cron` (ver abajo) | Que corra solo a una hora fija |

---

## Conceptos nuevos, en breve

- **Playwright**: controla un navegador real desde Python. Su ventaja clave es el
  *auto-wait*: antes de hacer clic o leer un elemento, espera a que exista y esté
  accionable. Eso elimina la mayoría de los `sleep` frágiles.
- **Storage state**: tras loguearte una vez, Playwright guarda cookies y
  `localStorage` en un JSON. Las corridas siguientes parten de ahí ya
  autenticadas.
- **headless vs headed**: *headed* = ventana visible (útil al aprender/depurar);
  *headless* = sin ventana (necesario en un servidor/cron sin pantalla, y más
  rápido).
- **cron**: el programador de tareas de Linux. Una línea le dice "ejecuta este
  comando a esta hora".

---

## 1) Instalación

Requisitos: Python 3.10+ en Linux (para `cron`).

```bash
# 1. Clona el repo y entra en la carpeta
cd Playwright_Test

# 2. Crea y activa un entorno virtual (aísla las dependencias del proyecto)
python3 -m venv .venv
source .venv/bin/activate        # en Linux/Mac

# 3. Instala las dependencias de Python
pip install -r requirements.txt

# 4. Descarga el navegador que usará Playwright (SOLO una vez, en tu máquina)
playwright install chromium

# 5. Copia la plantilla de configuración y ajústala si hace falta
cp .env.example .env
```

> **¿Por qué un entorno virtual (venv)?** Mantiene las librerías de este proyecto
> separadas del Python del sistema, así no chocan versiones entre proyectos.

---

## 2) Ejecutar, paso por paso

El proyecto está pensado para correrse **en orden**. Cada paso construye sobre el
anterior. Ejecuta siempre con el venv activado y desde la raíz del proyecto.

```bash
# Paso 1 — Smoke test: ¿funciona Playwright?
python scripts/00_smoke.py
#   → imprime el título de la página. Si ves un título, todo va bien.

# Paso 2 — Login y guardado de sesión (abre una ventana visible)
python scripts/01_login.py
#   → crea auth/storage_the_internet.json (la sesión guardada).

# Paso 3 — Descargar el reporte (headless; esto es lo que hará cron)
python scripts/run_download.py
#   → deja un archivo en data/reports/ y una línea en logs/runs.log

# Paso 4 y 5 — Llenar formularios con datos de SQLite, sin duplicar
python scripts/run_form.py
#   → procesa los registros pendientes. Córrelo DOS veces:
#     la segunda no debería quedar ningún pendiente (control de duplicados).

# Paso 6 — Disparo bajo demanda con FastAPI
uvicorn app.main:app --reload
#   en otra terminal:
curl -X POST http://127.0.0.1:8000/descargar-reporte
#   → dispara la MISMA descarga del Paso 3, pero por HTTP.
#     Documentación automática en http://127.0.0.1:8000/docs
```

---

## 3) Paso 7 — Programar con `cron`

`cron` es el programador de tareas de Linux. Su configuración (el *crontab*) es
una lista de líneas; cada una dice **cuándo** y **qué** ejecutar.

Abre tu crontab con:

```bash
crontab -e
```

Y añade una línea como esta (ajusta la ruta a donde clonaste el proyecto):

```cron
# ┌───────── minuto (0-59)
# │ ┌─────── hora (0-23)
# │ │ ┌───── día del mes (1-31)
# │ │ │ ┌─── mes (1-12)
# │ │ │ │ ┌─ día de la semana (0-6, domingo=0)
# │ │ │ │ │
  0 7 * * *  cd /ruta/absoluta/Playwright_Test && ./.venv/bin/python scripts/run_download.py >> logs/cron.log 2>&1
```

Qué significa y **por qué** cada parte:

- `0 7 * * *` → todos los días a las **07:00**. (`*` = "cualquiera").
- `cd /ruta/absoluta/...` → cron corre con un directorio y entorno **mínimos**;
  hay que ubicarse en el proyecto con una **ruta absoluta**.
- `./.venv/bin/python` → usamos el Python **del venv** (no el del sistema), así
  cron encuentra Playwright y las demás dependencias.
- `>> logs/cron.log 2>&1` → guarda la salida normal **y** los errores en un
  archivo. Como cron corre sin pantalla, este log es tu única ventana a lo que
  pasó.

**Consejo para probar sin esperar:** pon `* * * * *` (cada minuto) unos minutos,
revisa `logs/cron.log` y `data/reports/`, y luego vuelve al horario real. O
simplemente ejecuta a mano `./.venv/bin/python scripts/run_download.py`, que
reproduce EXACTAMENTE lo que hará cron.

> **Importante:** el login (Paso 2) abre ventana y es interactivo; NO se pone en
> cron. Se ejecuta a mano una vez para generar la sesión guardada, y cron solo
> ejecuta los scripts headless que la reutilizan.

---

## Estructura del proyecto

```
Playwright_Test/
├── requirements.txt         # dependencias con versiones
├── .env.example             # plantilla de configuración (se copia a .env)
├── config.py                # carga .env y define TODAS las rutas/constantes
├── src/
│   ├── db.py                # SQLite: leer pendientes, marcar procesado
│   ├── auth.py              # login + storage state (The Internet)
│   ├── report.py            # descargar_reporte()  ← función reutilizable
│   ├── flow_form.py         # navegar + llenar formulario (SauceDemo)
│   └── logger.py            # logging + captura de pantalla ante error
├── scripts/
│   ├── 00_smoke.py          # Paso 1: prueba mínima
│   ├── 01_login.py          # Paso 2: login (headed) y guardar sesión
│   ├── run_download.py      # Paso 3: entrypoint de cron (headless)
│   └── run_form.py          # Paso 5: itera registros y llena formularios
├── app/
│   └── main.py              # Paso 6: endpoint FastAPI (bajo demanda)
├── data/                    # (creada sola) base SQLite + reportes  [ignorada]
├── auth/                    # (creada sola) sesión guardada         [ignorada]
└── logs/                    # (creada sola) bitácora + capturas     [ignorada]
```

---

## Nota sobre el entorno de la nube (Claude Code web)

Este código se escribió en un contenedor de Claude Code en la web, cuyo acceso a
internet está **restringido por política** a hosts en lista blanca. Por eso los
flujos que abren `the-internet` y `saucedemo` **no se ejecutaron ahí** (esos
hosts responden 403 a través del proxy del entorno).

Lo que **sí** se verificó en ese entorno: que todos los módulos importan sin
error, que la lógica de SQLite (leer pendientes / marcar procesado / no duplicar)
funciona, que el navegador Chromium lanza, que la captura de pantalla ante error
se genera y se registra en el log, y que la app FastAPI carga y responde.

Los flujos completos contra los sitios de práctica se ejecutan en **tu** máquina
Linux con internet abierto, siguiendo la sección "Ejecutar, paso por paso".
