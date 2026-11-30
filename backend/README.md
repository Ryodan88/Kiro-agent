# ProcessHub — Backend

API REST de ProcessHub (FastAPI + SQLAlchemy + Pydantic + Alembic sobre SQLite).

> Estado: **Fase 2 — CRUD de procesos y logica de negocio**. Sobre la base de
> la Fase 1 (configuracion, modelos, migracion), se agregan los servicios y
> endpoints de Areas y Procesos: crear, listar con filtros, editar, eliminar
> (borrado logico), duplicar, codigo automatico, transiciones de estado con
> validacion, versionado y auditoria. Actividades, flujogramas, conocimiento,
> indicadores y exportaciones llegan en fases posteriores.

## Endpoints disponibles

| Metodo | Ruta | Descripcion |
|--------|------|-------------|
| GET/POST | `/api/areas` | Listar / crear areas |
| GET/PUT/DELETE | `/api/areas/{id}` | Ver / editar / eliminar area |
| GET | `/api/processes` | Listar con filtros (`q`, `area_id`, `status`, `responsible`) y paginacion |
| POST | `/api/processes` | Crear proceso (asigna codigo `PRH-####`) |
| GET/PUT/DELETE | `/api/processes/{id}` | Ver / editar / eliminar (borrado logico) |
| POST | `/api/processes/{id}/status` | Cambiar estado (valida campos minimos) |
| POST | `/api/processes/{id}/duplicate` | Duplicar proceso y sus entidades hijas |
| GET | `/api/processes/{id}/versions` | Historial de versiones del proceso |

## Requisitos

- Python 3.11+

## Instalacion

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
cp .env.example .env               # ajustar si es necesario
```

## Base de datos

El esquema se gestiona con Alembic. Para crear/actualizar la base local
(SQLite por defecto, `processhub.db`):

```bash
alembic upgrade head
```

Para generar una nueva migracion tras cambiar los modelos:

```bash
alembic revision --autogenerate -m "descripcion del cambio"
```

### Datos de demostracion

Para cargar datos ficticios de ejemplo (areas y procesos de RR.HH.):

```bash
python -m app.seed
```

## Ejecutar la API

```bash
uvicorn app.main:app --reload
```

- Salud: `GET http://localhost:8000/health`
- Documentacion interactiva: `http://localhost:8000/docs`

## Pruebas

```bash
pytest          # pruebas (usan una base SQLite temporal por test)
ruff check .    # analisis estatico
```

## Configuracion

Toda la configuracion se lee de variables de entorno (ver `.env.example`):

| Variable       | Descripcion                                   | Por defecto |
|----------------|-----------------------------------------------|-------------|
| `APP_NAME`     | Nombre de la aplicacion                        | `ProcessHub` |
| `ENVIRONMENT`  | `development` / `production`                   | `development` |
| `DATABASE_URL` | URL de conexion (SQLite o PostgreSQL)          | `sqlite:///./processhub.db` |
| `BACKUP_DIR`   | Carpeta de respaldos                           | `./backups` |
| `CORS_ORIGINS` | Origenes permitidos (separados por coma)       | `http://localhost:5173,...` |

## Estructura

```
backend/
├─ app/
│  ├─ core/        # config, base de datos, errores
│  ├─ models/      # modelos ORM (SQLAlchemy)
│  ├─ schemas/     # esquemas Pydantic (validacion/serializacion)
│  └─ main.py      # aplicacion FastAPI
├─ alembic/        # migraciones
└─ tests/          # pruebas (pytest)
```
