# Arquitectura de ProcessHub

## Visión general

ProcessHub es una aplicación local cliente-servidor con dos procesos
independientes:

- **Backend (API):** Python + FastAPI. Expone una API REST en JSON, contiene
  toda la lógica de negocio y persiste los datos. Capas: `routers` (HTTP) →
  `services` (reglas de negocio) → `models` (ORM/persistencia), con `schemas`
  (Pydantic) para validar entradas y salidas.
- **Frontend (UI):** React + TypeScript (Vite). Una aplicación de una sola
  página (SPA) que consume la API. No contiene reglas de negocio.

```
┌──────────────────────┐    HTTP/JSON    ┌───────────────────────────────┐
│ Frontend (Vite SPA)  │ ──────────────▶ │ Backend (FastAPI)             │
│ React + TypeScript   │                 │ routers → services → models   │
│ Tailwind, React Flow │ ◀────────────── │ schemas (Pydantic)            │
│ React Router, Recharts│                │ SQLAlchemy + Alembic          │
└──────────────────────┘                 └───────────────┬───────────────┘
                                                          │
                                                 ┌────────▼────────┐
                                                 │  SQLite (dev)   │
                                                 │  → PostgreSQL   │
                                                 └─────────────────┘
```

## Backend

- **FastAPI** para la API REST y la documentación automática (`/docs`).
- **SQLAlchemy 2.x** como ORM; **Alembic** para migraciones de esquema.
- **Pydantic v2** para validación y serialización.
- **SQLite** por defecto (archivo local). La capa de datos es neutral respecto
  al motor, de modo que migrar a **PostgreSQL** solo requiere cambiar
  `DATABASE_URL` y generar/aplicar migraciones.
- Estructura:
  - `app/core/` — configuración (variables de entorno), base de datos, errores.
  - `app/models/` — entidades del dominio (una por archivo).
  - `app/schemas/` — esquemas de entrada/salida.
  - `app/services/` — lógica de negocio (código automático, transiciones de
    estado, versionado, generación de flujograma, exportaciones, respaldo).
  - `app/routers/` — endpoints HTTP por recurso.
  - `app/seed.py` — datos de demostración.
  - `alembic/` — migraciones.
  - `tests/` — pruebas con pytest.

## Frontend

- **React + Vite + TypeScript**, estilado con **Tailwind CSS**.
- **React Router** para la navegación; **TanStack Query** para el acceso a datos
  (caché e invalidación); **Axios** como cliente HTTP.
- **React Flow** (`@xyflow/react`) para el editor de flujogramas; **Recharts**
  para los gráficos del dashboard.
- Estructura:
  - `src/components/` — layout (Sidebar, Shell) y componentes comunes (botones,
    tarjetas, notificaciones, insignias de estado).
  - `src/features/` — un directorio por módulo (dashboard, processes, intake,
    activities, diagram, analysis, knowledge, metrics, history, settings).
  - `src/lib/` — cliente API, etiquetas/estilos de estados, utilidades.
  - `src/types/` — tipos TypeScript que reflejan los esquemas del backend.

## Decisiones de diseño relevantes

- **Capas en el backend:** la lógica vive en `services`, no en los `routers`,
  para poder probarla sin HTTP y mantenerla ordenada.
- **Borrado lógico (soft delete)** en procesos: eliminar oculta el registro en
  lugar de destruirlo, como protección frente a borrados accidentales.
- **Enums como texto + restricciones CHECK**: portabilidad entre SQLite y
  PostgreSQL sin tipos específicos del motor.
- **Flujograma normalizado** (tablas de nodos y conexiones con referencia a su
  actividad/decisión) en vez de un único campo JSON, para conservar la relación
  entre el diagrama y los datos del proceso.
- **Configuración por variables de entorno**: no hay rutas ni credenciales fijas
  en el código.

## Preparación para el futuro (no implementado en esta versión)

- **PostgreSQL:** cambiar `DATABASE_URL` y aplicar migraciones.
- **Usuarios, roles y permisos:** las entidades de dominio están desacopladas de
  la identidad; los campos de auditoría/validación guardan el autor como texto
  para enlazarse luego a un usuario real.
- **Chatbot / IA:** la exportación de conocimiento produce JSON y Markdown con
  metadatos (proceso, fuente, fecha, estado), listos para una futura ingesta.
