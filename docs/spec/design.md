# ProcessHub — Diseño técnico

## Visión general

ProcessHub es una aplicación cliente-servidor local con dos procesos independientes:

- **Backend**: API REST en Python/FastAPI con SQLAlchemy (ORM), Pydantic (validación/serialización), Alembic (migraciones) y SQLite como motor inicial. Expone la lógica de negocio a través de servicios y persiste todo el dominio.
- **Frontend**: SPA en React + TypeScript (Vite), estilada con Tailwind + shadcn/ui, enrutada con React Router, con React Flow para el modelador de flujogramas y Recharts para los gráficos del dashboard/indicadores.

El frontend consume la API por HTTP (JSON). No hay lógica de negocio en el cliente: las reglas (códigos automáticos, transiciones de estado, validaciones de publicación, versionado) viven en el backend.

```
┌────────────────────────┐        HTTP/JSON        ┌──────────────────────────────┐
│  Frontend (Vite SPA)   │ ─────────────────────▶  │  Backend (FastAPI)           │
│  React + TS + Tailwind │                         │  routers → services → models │
│  shadcn/ui, React Flow │ ◀─────────────────────  │  Pydantic schemas            │
│  React Router, Recharts│                         │  SQLAlchemy + Alembic        │
└────────────────────────┘                         └──────────────┬───────────────┘
                                                                   │
                                                          ┌────────▼────────┐
                                                          │  SQLite (dev)   │
                                                          │  → PostgreSQL   │
                                                          └─────────────────┘
```

### Decisiones de diseño clave (y por qué)

| Decisión | Alternativas | Elección y motivo |
|---|---|---|
| Arquitectura en capas `router → service → repository/model` | lógica en routers | Mantenibilidad y testeo: los servicios concentran reglas de negocio y son testeables sin HTTP. |
| Soft delete (`deleted_at`) | borrado físico | Requisito 1.4 / 11.4: proteger frente a eliminación accidental y preservar integridad. |
| Enums en Python + columnas `String` con `CHECK` | enums nativos de BD | Portabilidad SQLite→PostgreSQL sin tipos enum específicos del motor. |
| Grafo del flujograma como entidad propia (`ProcessDiagram`) con nodos/edges normalizados y FK opcional a `Activity`/`Decision` | guardar todo el JSON de React Flow en un campo | Requisito "evitar un único JSON" + mantener relación nodo↔actividad. Se guarda estructura + posiciones. |
| Gráficos con Recharts | Chart.js, visx | Integra nativo con React, ligero, suficiente para barras/dona. |
| Migraciones con Alembic desde el inicio | `create_all` | Requisito 11.1 y preparación para PostgreSQL. |
| Config por variables de entorno (pydantic-settings) | rutas fijas | Requisito 11.6: no acoplar a un computador. |

### Stack y versiones objetivo
- Backend: Python 3.11, FastAPI, Uvicorn, SQLAlchemy 2.x, Pydantic v2, pydantic-settings, Alembic, OpenPyXL, ReportLab (PDF), pytest + httpx.
- Frontend: Node 22, React 18, TypeScript 5, Vite 5, Tailwind 3, shadcn/ui (Radix), React Router 6, React Flow (`@xyflow/react`), Recharts, Axios, TanStack Query, react-hook-form + zod, Vitest + Testing Library.

> Las versiones exactas se fijarán en la fase de scaffolding verificando compatibilidad (Tailwind/shadcn, React Flow). Si una dependencia presenta incompatibilidad se reporta y se propone alternativa antes de cambiar arquitectura.

---

## Estructura de carpetas

```
Kiro-agent/
├─ README.md
├─ docs/
│  ├─ architecture.md
│  ├─ data-model.md
│  └─ backup-restore.md
├─ backend/
│  ├─ .env.example
│  ├─ pyproject.toml            # deps + config pytest/ruff
│  ├─ alembic.ini
│  ├─ alembic/
│  │  ├─ env.py
│  │  └─ versions/
│  ├─ app/
│  │  ├─ main.py                # crea FastAPI, monta routers, CORS
│  │  ├─ core/
│  │  │  ├─ config.py           # Settings (pydantic-settings, .env)
│  │  │  ├─ database.py         # engine, SessionLocal, Base, get_db
│  │  │  └─ errors.py           # excepciones de dominio + handlers
│  │  ├─ models/                # SQLAlchemy ORM (una entidad por archivo)
│  │  │  ├─ base.py             # Mixins: TimestampMixin, SoftDeleteMixin
│  │  │  ├─ area.py  process.py  activity.py  decision.py
│  │  │  ├─ process_io.py  problem.py  improvement.py
│  │  │  ├─ document.py  knowledge.py  validation.py
│  │  │  ├─ diagram.py  version.py  audit.py
│  │  ├─ schemas/               # Pydantic v2 (in/out por entidad)
│  │  ├─ services/              # lógica de negocio
│  │  │  ├─ process_service.py  (código auto, transiciones, duplicar)
│  │  │  ├─ diagram_service.py  (generar flujograma desde actividades)
│  │  │  ├─ knowledge_service.py (reglas de publicable)
│  │  │  ├─ metrics_service.py  (indicadores del dashboard/reportes)
│  │  │  ├─ version_service.py  (snapshots y versiones)
│  │  │  ├─ export_service.py   (excel/csv/json/pdf/markdown)
│  │  │  └─ backup_service.py   (respaldo/restauración)
│  │  ├─ routers/               # endpoints por recurso
│  │  └─ seed.py                # datos ficticios de demostración
│  └─ tests/                    # pytest (CRUD, validaciones, export, diagrama)
└─ frontend/
   ├─ .env.example
   ├─ package.json  vite.config.ts  tailwind.config.js  tsconfig.json
   └─ src/
      ├─ main.tsx  App.tsx  router.tsx
      ├─ lib/ (api client axios, query client, utils)
      ├─ components/
      │  ├─ ui/                 # shadcn/ui
      │  ├─ layout/             # Sidebar, Topbar, Shell
      │  └─ common/             # DataTable, StatCard, StatusBadge, Toaster
      ├─ features/
      │  ├─ dashboard/
      │  ├─ processes/          # listado, detalle con pestañas
      │  ├─ intake/             # formulario de levantamiento (secciones)
      │  ├─ activities/ decisions/ problems/
      │  ├─ diagram/            # editor React Flow + nodos custom
      │  ├─ analysis/           # oportunidades de mejora
      │  ├─ knowledge/          # base de conocimiento + export
      │  ├─ metrics/            # indicadores + reportes
      │  ├─ history/            # versiones e historial
      │  └─ settings/           # config + respaldo
      ├─ hooks/  types/  (tipos TS espejo de los schemas)
      └─ styles/
```

---

## Modelo de datos

Todas las entidades de dominio incluyen `id` (PK, entero autoincremental), `created_at`, `updated_at` y, cuando aplica, `deleted_at` (soft delete). Los enums se guardan como `String` con restricción de valores validada por Pydantic y `CHECK` en migración.

### Entidades y campos principales

**Area**
- `id`, `name` (único), `description`, timestamps.
- Relaciones: 1─N `Process`.

**Process**
- `id`, `code` (único, ej. `PRH-0001`), `name` (obligatorio), `area_id` (FK→Area, nullable), `category`, `description`, `objective`, `main_responsible`, `frequency`, `status` (enum estado de levantamiento), `current_version` (int, default 1).
- Contexto: `trigger_event`, `prerequisites`, `required_inputs`, `systems`, `expected_result`, `target_user_area`.
- `observations`.
- timestamps + `deleted_at`.
- Relaciones: 1─N `ProcessParticipant`, `Activity`, `Decision`, `ProcessInput`, `ProcessOutput`, `Problem`, `ImprovementOpportunity`, `Document`, `KnowledgeEntry`, `ProcessVersion`; 1─1 `ProcessDiagram`.

**ProcessParticipant**
- `id`, `process_id` (FK), `name`, `role`, timestamps.

**Activity**
- `id`, `process_id` (FK), `name`, `description`, `order_index` (int), `responsible_role`, `area`, `type` (enum tipos de actividad), `required_input`, `generated_output`, `system_used`, `estimated_time`, `observations`, timestamps.
- Relación opcional: `decision_id` (FK→Decision, nullable, para actividades tipo decisión).

**Decision**
- `id`, `process_id` (FK), `question`, `description`, timestamps.
- 1─N `DecisionOutcome` (`id`, `decision_id`, `label` ej. "Sí"/"No", `result_description`, `next_activity_id` nullable).

**ProcessInput / ProcessOutput**
- `id`, `process_id` (FK), `name`, `description`, `source`/`destination`, timestamps.

**Problem**
- `id`, `process_id` (FK), `category` (enum categorías de problema), `description`, `activity_id` (FK nullable), timestamps.

**ImprovementOpportunity**
- `id`, `process_id` (FK), `problem_statement`, `description`, `cause`, `effect`, `activity_id` (FK nullable), `proposal`, `expected_benefit`, `priority` (enum), `status` (enum estado de mejora), `observations`, timestamps.

**Document**
- `id`, `process_id` (FK nullable), `title`, `source_ref` (ruta/URL/descripción), `description`, timestamps.

**KnowledgeEntry**
- `id`, `process_id` (FK nullable), `title`, `category`, `topic_question`, `answer_explanation`, `steps` (lista ordenada → tabla `KnowledgeStep` o campo texto estructurado; se usa tabla `KnowledgeStep` para no meter todo en un JSON), `info_responsible`, `document_id` (FK nullable), `review_date`, `status` (enum conocimiento), `pending_confirmation` (bool), `observations`, timestamps.
- `KnowledgeStep`: `id`, `knowledge_entry_id` (FK), `order_index`, `text`.

**Validation**
- `id`, `entity_type` (ej. `process`/`knowledge`), `entity_id`, `validated_by`, `validated_at`, `result` (validado/rechazado), `notes`, timestamps. Registro genérico de validaciones.

**ProcessDiagram** (1─1 con Process)
- `id`, `process_id` (FK único), `layout_meta` (zoom/viewport), timestamps.
- 1─N `DiagramNode`: `id`, `diagram_id` (FK), `node_key` (id estable usado por React Flow), `type` (inicio/fin/actividad/decision/documento/sistema_externo), `label`, `pos_x`, `pos_y`, `activity_id` (FK nullable), `decision_id` (FK nullable).
- 1─N `DiagramEdge`: `id`, `diagram_id` (FK), `source_key`, `target_key`, `label` (p.ej. "Sí"/"No").

**ProcessVersion**
- `id`, `process_id` (FK), `version_number` (int), `snapshot` (JSON del estado completo del proceso al momento — aquí sí es apropiado un snapshot), `change_summary`, `previous_status`, `new_status`, `observations`, `created_at`.

**AuditLog**
- `id`, `entity_type`, `entity_id`, `action` (create/update/delete/status_change), `changes` (JSON de campos cambiados), `created_at`.

### Diagrama de relaciones (resumen)

```
Area 1──N Process
Process 1──N {Participant, Activity, Decision, Input, Output, Problem, Improvement, Document, Knowledge, ProcessVersion}
Process 1──1 ProcessDiagram 1──N {DiagramNode, DiagramEdge}
Decision 1──N DecisionOutcome
Activity 0..1──* DiagramNode     (nodo puede referenciar su actividad)
Activity 0..1── Problem/Improvement (relación opcional)
KnowledgeEntry 1──N KnowledgeStep ; KnowledgeEntry 0..1── Document
Validation / AuditLog → referencia genérica (entity_type + entity_id)
```

### Integridad y reglas
- FK con `ON DELETE` gestionado por capa de servicio (soft delete en Process; hijos quedan ocultos vía join por `process.deleted_at IS NULL`).
- `CHECK` constraints para enums en migración.
- Índices en `Process.code`, `Process.status`, `Process.area_id`, y FKs de hijos.
- Unicidad: `Area.name`, `Process.code`.

---

## Lógica de negocio (servicios)

- **Código automático** (`process_service`): formato `PRH-####` con contador basado en el máximo existente; único.
- **Transiciones de estado**: valida campos mínimos antes de `documentado`/`validado`/`preparado_chatbot`; cada transición genera `ProcessVersion` + `AuditLog`.
- **Duplicar proceso**: copia ficha + hijos (actividades/decisiones/IO/problemas), nuevo código, estado `borrador`, sin versiones ni diagrama heredado.
- **Generar flujograma** (`diagram_service`): a partir de actividades ordenadas y decisiones, crea nodo `inicio`, nodos `actividad`/`decision` enlazados por `activity_id`/`decision_id`, edges secuenciales (y ramas etiquetadas desde `DecisionOutcome`), nodo `fin`. Autolayout vertical simple (x fijo, y por orden). Si ya existe diagrama, ofrece regenerar o sincronizar etiquetas.
- **Publicable** (`knowledge_service`): solo permite `publicable` si `status == validado`, `pending_confirmation == false` y campos mínimos (título, respuesta, responsable, fuente) presentes; si no, devuelve error con motivo.
- **Indicadores** (`metrics_service`): agregaciones SQL (counts por estado/área, % documentados/validados, pendientes). Soporta filtros (área, categoría, estado, responsable, fecha).
- **Versionado** (`version_service`): snapshot JSON del proceso + incremento de `current_version`; marca contenidos de conocimiento del proceso como candidatos a `desactualizado` cuando cambia el proceso.
- **Exportaciones** (`export_service`): JSON/CSV/Excel (OpenPyXL)/PDF (ReportLab)/Markdown. Conocimiento conserva proceso, fuente, fecha de actualización y estado de validación.
- **Respaldo** (`backup_service`): copia del archivo SQLite a `backups/` con timestamp; restauración desde archivo; endpoints protegidos con confirmación.

---

## API REST (resumen de endpoints)

Base `/api`. CRUD REST estándar; solo se listan los no triviales.

- `GET/POST /areas`, `GET/PUT/DELETE /areas/{id}`
- `GET /processes` (filtros: `q`, `area`, `status`, `responsible`, paginación) · `POST /processes`
- `GET/PUT/DELETE /processes/{id}` · `POST /processes/{id}/duplicate` · `POST /processes/{id}/status`
- `GET/POST /processes/{id}/activities` · `PUT/DELETE /activities/{id}` · `POST /processes/{id}/activities/reorder`
- `GET/POST /processes/{id}/decisions` · `.../outcomes`
- `GET/POST /processes/{id}/inputs` · `.../outputs` · `.../problems`
- `GET/POST /processes/{id}/improvements` · `PUT/DELETE /improvements/{id}` (filtros categoría/prioridad/estado)
- `GET /processes/{id}/diagram` · `PUT /processes/{id}/diagram` (guardar) · `POST /processes/{id}/diagram/generate`
- `GET/POST /knowledge` (filtros categoría/proceso/estado/búsqueda) · `PUT/DELETE /knowledge/{id}` · `POST /knowledge/{id}/publish`
- `POST /knowledge/export?format=json|csv|xlsx|md` (body: ids seleccionados)
- `GET /metrics/dashboard` · `GET /metrics/report` (+ filtros) · `GET /metrics/report/export?format=xlsx|pdf`
- `GET /processes/{id}/versions` · `GET /versions/{id}`
- `POST /backup` · `POST /restore` · `GET /backups`

Manejo de errores: excepciones de dominio → handlers que devuelven `{ "detail": ... , "code": ... }` con HTTP 400/404/409/422; validación Pydantic → 422.

---

## Frontend — UI y componentes

- **Shell**: `Sidebar` (9 secciones del Requisito 12.1), `Topbar` con búsqueda global, área de contenido responsive. Estética SaaS minimalista (Linear/Notion): tipografía jerárquica, pocos colores, `StatusBadge` por estado.
- **Dashboard**: `StatCard` para indicadores, `Recharts` (barras por estado, dona por área), lista de actividad reciente y pendientes.
- **Procesos**: `DataTable` con búsqueda/filtros (TanStack Query para fetch/caché); página de detalle con pestañas (Resumen, Levantamiento, Actividades, Flujograma, Análisis, Documentación, Conocimiento, Historial).
- **Levantamiento (intake)**: formulario por secciones con react-hook-form + zod; guardado como borrador sin exigir todos los campos; autosave opcional.
- **Actividades/Decisiones/Problemas**: tablas editables + modales; reordenamiento de actividades.
- **Flujograma**: React Flow con nodos custom (inicio/fin/actividad/decision/documento/sistema), panel de propiedades, botón "Generar desde actividades", guardar (persist posiciones), exportar PNG/JSON, edges con etiqueta.
- **Análisis**: CRUD de oportunidades con filtros.
- **Conocimiento**: listado filtrable, editor con pasos ordenados, badge de "pendiente de confirmación", acción "Publicar" (validada por backend), exportación multi-formato con selección.
- **Indicadores**: filtros + gráficos + exportar Excel/PDF.
- **Historial**: timeline de versiones y diff de estado; aviso de contenidos a revisar.
- **Configuración**: variables mostradas (sin secretos), respaldo/restauración con confirmación.
- **Feedback**: Toaster (shadcn) para éxito/error; estados de carga y vacíos explícitos.

Tipos TS en `src/types` como espejo de los schemas Pydantic (o generados desde el OpenAPI de FastAPI).

---

## Estrategia de pruebas

- **Backend (pytest + httpx, SQLite en memoria/temporal)**: CRUD de procesos; generación de código único; guardar borrador con campos vacíos; transición de estado con validación de campos mínimos; relaciones proceso↔actividades; generación de flujograma desde actividades/decisiones y persistencia; regla de `publicable`; cálculo de indicadores; exportaciones (archivo válido: cabeceras XLSX/PDF, JSON parseable, CSV/MD con columnas esperadas); respaldo/restauración.
- **Frontend (Vitest + Testing Library, smoke)**: render del shell y rutas; render del dashboard con datos mock; formulario de intake valida mínimos; render del editor de flujograma.
- **Criterio de avance**: cada fase cierra con sus pruebas en verde antes de continuar (metodología del prompt, etapa 6).

---

## Preparación para el futuro (sin implementar en v1)
- Portabilidad PostgreSQL: tipos neutrales, Alembic, sin SQL específico de SQLite en servicios.
- Usuarios/roles/permisos: entidades de dominio desacopladas de identidad; `AuditLog`/`Validation` ya guardan `*_by` como texto para luego enlazar a `user_id`.
- Chatbot: exportación de conocimiento en JSON/Markdown con metadatos (proceso, fuente, fecha, estado) lista para ingesta.
