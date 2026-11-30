# ProcessHub

Plataforma local para el **levantamiento, modelamiento y gestión de procesos
organizacionales**, orientada inicialmente al área de Recursos Humanos.

- **Backend:** Python + FastAPI + SQLAlchemy + SQLite (ver `backend/`).
- **Frontend:** React + TypeScript + Vite + Tailwind (ver `frontend/`).
- La aplicación funciona de forma **local** y **sin internet** una vez
  instaladas las dependencias. No incluye inteligencia artificial en esta
  versión, pero está preparada para incorporarla después.

> Estado: **versión funcional completa + rediseño visual + asistente de IA**.
> Incluye procesos, actividades, decisiones, flujograma, análisis, base de
> conocimiento, indicadores con reportes exportables, historial,
> respaldo/restauración y un **asistente de IA opcional** (Gemini) que crea
> procesos a partir de una descripción en lenguaje natural.

### Asistente de IA (opcional)

En el menú, **Asistente IA** permite describir un proceso con tus palabras y
que la IA lo cree estructurado (en estado *pendiente de validación*, para que lo
revises). Es opcional y requiere una clave de Google Gemini en el `.env` del
backend (`GEMINI_API_KEY`). Sin clave, el resto de la app funciona igual. Ver
`backend/README.md` para los detalles.

---

## Forma fácil (Windows): archivos de doble clic

Requisitos: **Python 3.11+** y **Node.js 20+** instalados.

1. Doble clic en `scripts\iniciar-backend.bat` (deja la ventana abierta).
2. Doble clic en `scripts\iniciar-frontend.bat` (deja la ventana abierta).
3. Abre `http://localhost:5173`.

La primera vez instalan todo automáticamente; las siguientes arrancan rápido.
Para apagar: `Ctrl + C` en cada ventana. Más detalles en `scripts/LEEME.txt`.

---

## Cómo ejecutarlo manualmente (guía paso a paso)

Necesitas **dos terminales**: una para el backend (el "cerebro") y otra para el
frontend (las pantallas). Requisitos previos: **Python 3.11+** y **Node.js 20+**.

### 1. Backend (terminal 1)

**En Windows (PowerShell):**

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
copy .env.example .env
alembic upgrade head               # crea la base de datos
python -m app.seed                 # carga datos de demostración (opcional)
uvicorn app.main:app --reload      # inicia la API en http://localhost:8000
```

> Si PowerShell no deja activar el entorno (`.venv\Scripts\Activate.ps1`),
> ejecuta una vez: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` y
> acepta. Alternativa: usa `.venv\Scripts\activate.bat` desde `cmd`.

**En macOS / Linux:**

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
alembic upgrade head
python -m app.seed
uvicorn app.main:app --reload
```

Deja esta terminal abierta. Puedes comprobar que funciona abriendo
http://localhost:8000/health en el navegador (debe responder `{"status":"ok"}`).

### 2. Frontend (terminal 2)

En cualquier sistema (los comandos de `npm` son iguales en Windows, macOS y Linux):

```bash
cd frontend
npm install
npm run dev                        # inicia la interfaz en http://localhost:5173
```

### 3. Usar la aplicación

Abre **http://localhost:5173** en tu navegador. Verás:

- **Dashboard**: tarjetas e indicadores calculados desde los datos reales.
- **Procesos**: el listado, con búsqueda y filtros. Puedes duplicar o eliminar.
- **Levantamiento**: el formulario para crear un proceso (solo el nombre es
  obligatorio; el resto puedes completarlo después).
- Al abrir un proceso, verás su detalle con pestañas:
  - **Actividades**: agrega y ordena las actividades del proceso.
  - **Flujograma**: genera el diagrama automáticamente desde las actividades,
    muévelo, conéctalo y guárdalo.
  - **Análisis**: registra problemas detectados y oportunidades de mejora.

- **Base de conocimiento**: crea contenidos, publícalos y expórtalos.
- **Indicadores**: reportes con filtros y descarga en Excel/PDF.
- **Configuración**: crea y restaura respaldos de la base de datos.

Para cargar datos de ejemplo al empezar, ejecuta `python -m app.seed` en el
backend (ver abajo). Para respaldar/restaurar, ver `docs/backup-restore.md`.

---

## Documentación

- `docs/spec/` — requisitos, diseño técnico y plan de tareas por fases.
- `backend/README.md` — detalles del backend y la API.
- `frontend/README.md` — detalles del frontend.
