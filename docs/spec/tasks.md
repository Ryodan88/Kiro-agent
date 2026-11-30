# ProcessHub — Plan de implementación

Tareas incrementales derivadas de `requirements.md` y `design.md`. Cada tarea cierra con sus pruebas/verificación antes de avanzar. Las referencias `_Requisitos: X.Y_` enlazan con los criterios de aceptación.

## Fase 1 — Estructura y persistencia (backend base) ✅ COMPLETADA

- [x] 1. Inicializar el proyecto backend
  - Crear `backend/` con `pyproject.toml` (FastAPI, Uvicorn, SQLAlchemy 2.x, Pydantic v2, pydantic-settings, Alembic, OpenPyXL, ReportLab, pytest, httpx, ruff), `.env.example`, `app/main.py` y `app/core/{config,database,errors}.py`.
  - Verificar versiones compatibles antes de fijarlas; levantar `uvicorn` con un endpoint `/health`.
  - _Requisitos: 11.6, 13.3_

- [x] 2. Definir mixins y modelos ORM del dominio
  - `base.py` (TimestampMixin, SoftDeleteMixin) y los modelos: Area, Process, ProcessParticipant, Activity, Decision, DecisionOutcome, ProcessInput, ProcessOutput, Problem, ImprovementOpportunity, Document, KnowledgeEntry, KnowledgeStep, Validation, ProcessDiagram, DiagramNode, DiagramEdge, ProcessVersion, AuditLog, con relaciones y restricciones.
  - _Requisitos: 5 (modelo), 10, 13.1, 13.2_

- [x] 3. Configurar Alembic y generar migración inicial
  - `alembic.ini`, `alembic/env.py` apuntando a `Base.metadata` y a la URL de `Settings`; migración con tablas, FKs, índices, `CHECK` de enums y unicidad (`Area.name`, `Process.code`).
  - Aplicar migración sobre SQLite y verificar esquema.
  - _Requisitos: 11.1, 13.1_

- [x] 4. Schemas Pydantic y utilidades de capa de datos (Area y Process; resto en Fase 2)
  - Schemas in/out por entidad con validación de enums y campos obligatorios mínimos; `get_db`, manejo de errores de dominio y handlers HTTP.
  - _Requisitos: 11.2_

- [x] 5. Pruebas base de persistencia
  - pytest con BD temporal: crear Area y Process, persistencia tras reconexión, soft delete oculta registros.
  - _Requisitos: 1.6, 11.1_

## Fase 2 — CRUD de procesos y lógica de negocio core ✅ COMPLETADA

- [x] 6. Servicio y endpoints de Area
  - CRUD de áreas con unicidad de nombre.
  - _Requisitos: 1, 12.2_

- [x] 7. Servicio y endpoints de Process (CRUD + código automático)
  - `process_service`: generación de `PRH-####` único; crear/editar/consultar/eliminar (soft delete); listado con filtros (`q`, área, estado, responsable) y paginación; `updated_at` automático.
  - _Requisitos: 1.1, 1.2, 1.3, 1.4, 1.6, 12.2_

- [x] 8. Transiciones de estado + versionado + auditoría
  - `POST /processes/{id}/status` con validación de campos mínimos por estado; `version_service` crea `ProcessVersion` (snapshot, estado anterior/nuevo, resumen) y `AuditLog`.
  - _Requisitos: 2.5, 10.1, 10.2_

- [x] 9. Duplicar proceso
  - `POST /processes/{id}/duplicate`: copia ficha + hijos, nuevo código, estado `borrador`, sin versiones ni diagrama.
  - _Requisitos: 1.5_

- [x] 10. Pruebas de procesos
  - Código único, guardar borrador con campos vacíos, bloqueo de transición si faltan mínimos, duplicado correcto, filtros del listado.
  - _Requisitos: 1.1, 1.2, 1.5, 2.5_

## Fase 3 — Interfaz principal (frontend base) ✅ COMPLETADA

- [x] 11. Inicializar frontend
  - `frontend/` con Vite + React + TS, Tailwind, shadcn/ui, React Router, Axios, TanStack Query; `.env.example` con URL de API; cliente API y layout Shell (Sidebar con las 9 secciones + Topbar con búsqueda global) responsive.
  - _Requisitos: 12.1, 12.4, 14.1_

- [x] 12. Listado de procesos
  - `DataTable` con columnas nombre/área/responsable/estado/fecha/acciones, búsqueda y filtros, StatusBadge, acciones crear/editar/eliminar/duplicar con confirmación y toasts.
  - _Requisitos: 12.2, 12.4, 11.4_

- [x] 13. Página de detalle con pestañas (Resumen y Levantamiento activas; resto en fases siguientes)
  - Ruta `/processes/:id` con pestañas: Resumen, Levantamiento, Actividades, Flujograma, Análisis, Documentación, Conocimiento, Historial (estructura y navegación).
  - _Requisitos: 12.3_

- [x] 14. Formulario de levantamiento (intake)
  - react-hook-form + zod, secciones Identificación y Contexto; guardar como borrador sin exigir todos los campos; feedback de validación al elevar estado.
  - _Requisitos: 2.1, 2.2, 2.3, 2.4, 2.5_

- [x] 15. Dashboard (indicadores, gráficos por estado/área, actividad reciente, pendientes)
  - `GET /metrics/dashboard`; StatCards de los indicadores, gráficos por estado y por área (Recharts), actividad reciente y pendientes de revisión.
  - _Requisitos: 8.1, 8.2, 8.3_
  - (Depende del servicio de métricas: implementar `metrics_service` básico aquí o en tarea 23.)

## Fase 4 — Funcionalidades de proceso (actividades, decisiones, flujograma, análisis) ✅ COMPLETADA

- [x] 16. Actividades (backend + UI)
  - CRUD + reorden; campos completos y tipos de actividad; relación con proceso.
  - _Requisitos: 3.1, 3.2, 3.4_

- [x] 17. Decisiones y problemas (backend + UI)
  - Decisiones con `DecisionOutcome`; problemas con categorías y actividad relacionada opcional; vínculo actividad↔decisión.
  - _Requisitos: 3.3, 4.1, 4.2, 4.3_

- [x] 18. Generación de flujograma desde actividades/decisiones
  - `diagram_service.generate`: nodos inicio/fin/actividad/decision enlazados a sus registros, edges secuenciales y ramas etiquetadas; `POST /processes/{id}/diagram/generate`.
  - _Requisitos: 5.3, 5.6_

- [x] 19. Persistencia y edición del flujograma
  - `GET/PUT /processes/{id}/diagram` guardando nodos/edges/posiciones y relación nodo↔actividad/decisión; sincronización de etiqueta cuando cambia la actividad.
  - _Requisitos: 5.4, 5.5_

- [x] 20. Editor React Flow (UI)
  - Nodos custom por tipo, crear/editar/eliminar/mover, conectar/editar conexiones con etiquetas, zoom, guardar, botón "Generar desde actividades", exportar PNG/JSON. Swimlanes por área solo si es viable.
  - _Requisitos: 5.1, 5.2, 5.7, 5.8_

- [x] 21. Análisis y oportunidades de mejora (backend + UI)
  - CRUD con todos los campos, categorías, prioridad y estados; filtros por categoría/prioridad/estado; sin IA.
  - _Requisitos: 6.1, 6.2, 6.3_

- [x] 22. Pruebas de fase 4
  - Relación proceso↔actividades, generación de flujograma, persistencia del diagrama, CRUD de oportunidades.
  - _Requisitos: 3.4, 5.3, 5.4, 6.1_

## Fase 5 — Conocimiento, indicadores, historial y exportaciones ✅ COMPLETADA

- [x] 23. Servicio de métricas completo
  - `metrics_service`: totales, % documentados/validados, por estado/área, oportunidades, contenidos, % validados, pendientes; filtros área/categoría/estado/responsable/fecha; `GET /metrics/report`.
  - _Requisitos: 9.1, 9.2, 9.4, 8.3_

- [x] 24. Base de conocimiento (backend + UI)
  - CRUD con `KnowledgeStep`, `pending_confirmation`, documento/fuente; búsqueda y filtros por categoría/proceso/estado; distinción documentado vs pendiente.
  - _Requisitos: 7.1, 7.2, 7.4_

- [x] 25. Regla de publicable y validaciones
  - `knowledge_service.publish`: solo `publicable` si validado, sin pendiente de confirmación y con campos mínimos; registro en `Validation`; motivo de rechazo.
  - _Requisitos: 7.3_

- [x] 26. Exportaciones
  - `export_service`: conocimiento → JSON/CSV/Excel/Markdown conservando proceso, fuente, fecha, estado; reportes de indicadores → Excel/PDF. Endpoints + UI de descarga con selección.
  - _Requisitos: 7.5, 9.3, 13.4_

- [x] 27. Historial y versiones (UI) + marcado de contenidos a revisar
  - Timeline de versiones por proceso, consulta de versiones anteriores; señalar contenidos de conocimiento candidatos a `desactualizado` cuando cambia el proceso.
  - _Requisitos: 10.2, 10.3_

- [x] 28. Indicadores (UI)
  - Sección con filtros, gráficos y exportación Excel/PDF conectada a `metrics_service`.
  - _Requisitos: 9.1, 9.2, 9.3_

## Fase 6 — Respaldo, datos de demo, pruebas y documentación ✅ COMPLETADA

- [x] 29. Respaldo y restauración
  - `backup_service` + endpoints `POST /backup`, `POST /restore`, `GET /backups`; UI en Configuración con confirmación; protección frente a borrado accidental.
  - _Requisitos: 11.3, 11.4_

- [x] 30. Seed de datos ficticios de demostración
  - `app/seed.py`: áreas y procesos de RR.HH. ficticios (ej. solicitud de vacaciones), con actividades, decisiones, problemas, oportunidades y conocimiento; claramente marcados como demo, sin datos personales reales.
  - _Requisitos: 14.3, 11.5 (sin datos sensibles)_

- [x] 31. Pruebas integrales y estabilización
  - Backend: CRUD, persistencia tras reinicio, relaciones, generación de flujograma, exportaciones válidas, respaldo/restauración, regla de publicable, indicadores. Frontend: smoke de rutas, dashboard, intake, editor. Corregir errores de fases previas.
  - _Requisitos: 14.4, y verificación de todos los criterios de calidad de la sección 8 del prompt_

- [x] 32. Documentación y entregables
  - `README.md` (instalar/ejecutar frontend y backend, seed, respaldo), `docs/architecture.md`, `docs/data-model.md`, `docs/backup-restore.md`, `.env.example` en ambos lados.
  - _Requisitos: 14.2, 14.5_

- [x] 33. Revisión final de calidad
  - Verificar: sin botones decorativos, UI consistente, datos demo no mezclados, exportaciones generan archivos válidos, indicadores desde BD, persistencia confirmada.
  - _Requisitos: 14.1, y criterios 1–12 de la sección 8 del prompt_
