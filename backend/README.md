# ProcessHub — Backend

API REST de ProcessHub (FastAPI + SQLAlchemy + Pydantic + Alembic sobre SQLite).

> Estado: **Fase 1 — estructura y persistencia**. Se incluyen configuracion,
> modelos del dominio, migracion inicial y pruebas base. Los endpoints de
> dominio (procesos, actividades, flujogramas, etc.) se agregan en fases
> posteriores.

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
