# ProcessHub

Plataforma local para el **levantamiento, modelamiento y gestión de procesos
organizacionales**, orientada inicialmente al área de Recursos Humanos.

- **Backend:** Python + FastAPI + SQLAlchemy + SQLite (ver `backend/`).
- **Frontend:** React + TypeScript + Vite + Tailwind (ver `frontend/`).
- La aplicación funciona de forma **local** y **sin internet** una vez
  instaladas las dependencias. No incluye inteligencia artificial en esta
  versión, pero está preparada para incorporarla después.

> Avance actual: **Fase 3** — backend con CRUD de procesos y la primera versión
> de la interfaz (dashboard, listado, formulario de levantamiento y detalle).

---

## Cómo ejecutarlo (guía paso a paso)

Necesitas **dos terminales**: una para el backend (el "cerebro") y otra para el
frontend (las pantallas). Requisitos previos: **Python 3.11+** y **Node.js 20+**.

### 1. Backend (terminal 1)

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
cp .env.example .env
alembic upgrade head               # crea la base de datos
python -m app.seed                 # carga datos de demostración (opcional)
uvicorn app.main:app --reload      # inicia la API en http://localhost:8000
```

Deja esta terminal abierta. Puedes comprobar que funciona abriendo
http://localhost:8000/health en el navegador (debe responder `{"status":"ok"}`).

### 2. Frontend (terminal 2)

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
- Al abrir un proceso, verás su detalle con pestañas y podrás cambiar su estado.

Las demás secciones del menú aparecen marcadas como "disponible próximamente"
y se completan en las siguientes fases.

---

## Documentación

- `docs/spec/` — requisitos, diseño técnico y plan de tareas por fases.
- `backend/README.md` — detalles del backend y la API.
- `frontend/README.md` — detalles del frontend.
