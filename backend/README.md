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
| GET/POST | `/api/processes/{id}/activities` | Listar / crear actividades |
| POST | `/api/processes/{id}/activities/reorder` | Reordenar actividades |
| PUT/DELETE | `/api/activities/{id}` | Editar / eliminar actividad |
| GET/POST | `/api/processes/{id}/decisions` | Listar / crear decisiones (con resultados) |
| PUT/DELETE | `/api/decisions/{id}` | Editar / eliminar decisión |
| GET/POST | `/api/processes/{id}/problems` | Listar / crear problemas detectados |
| PUT/DELETE | `/api/problems/{id}` | Editar / eliminar problema |
| GET/POST | `/api/processes/{id}/improvements` | Listar (con filtros) / crear oportunidades de mejora |
| PUT/DELETE | `/api/improvements/{id}` | Editar / eliminar oportunidad |
| GET/PUT | `/api/processes/{id}/diagram` | Obtener / guardar el flujograma |
| POST | `/api/processes/{id}/diagram/generate` | Generar flujograma desde las actividades |
| GET/POST | `/api/knowledge` | Listar (con filtros) / crear contenidos de conocimiento |
| GET/PUT/DELETE | `/api/knowledge/{id}` | Ver / editar / eliminar contenido |
| POST | `/api/knowledge/{id}/publish` | Marcar como publicable (si cumple condiciones) |
| POST | `/api/knowledge/export?format=json\|csv\|xlsx\|md` | Exportar contenidos |
| GET | `/api/metrics/dashboard` | Indicadores del dashboard |
| GET | `/api/metrics/report` | Reporte de indicadores (con filtros) |
| GET | `/api/metrics/report/export?format=xlsx\|pdf` | Exportar reporte |
| GET/POST | `/api/backups` | Listar / crear respaldos de la base de datos |
| POST | `/api/backups/restore` | Restaurar desde un respaldo |
| GET | `/api/ai/status` | Indica si el asistente de IA está configurado |
| POST | `/api/ai/structure` | Estructura un proceso desde texto (sin guardar) |
| POST | `/api/ai/create-process` | Crea el proceso con IA (pendiente de validación) |

## Asistente de IA (opcional)

El asistente usa **Google Gemini** para estructurar un proceso a partir de una
descripción en lenguaje natural y guardarlo en estado *pendiente de validación*.

- Es **opcional**: si no se configura, el resto de la app funciona igual y la
  sección de IA muestra que no está disponible.
- Requiere **internet** y envía el texto del proceso a Google (es la única parte
  de la app que contacta un servicio externo).
- Configuración: obtén una clave gratuita en
  [Google AI Studio](https://aistudio.google.com/apikey) y ponla en el `.env`:

  ```
  GEMINI_API_KEY=tu_clave_aqui
  GEMINI_MODEL=gemini-3.5-flash
  ```

  Reinicia el backend. La clave nunca se guarda en el código ni en el repositorio.

  > Si en el futuro Google retira el modelo, la app mostrará un error 404
  > indicando cuál usar. Basta con actualizar `GEMINI_MODEL` en el `.env` con el
  > modelo sugerido y reiniciar el backend; no hay que tocar código.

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
