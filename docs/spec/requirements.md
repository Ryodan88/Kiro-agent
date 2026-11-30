# ProcessHub — Requisitos

## Introducción

ProcessHub es una plataforma de gestión de procesos organizacionales orientada al levantamiento, análisis, documentación y estructuración de procesos del área de Recursos Humanos. La primera versión funciona de forma local (SQLite), sin internet una vez instaladas las dependencias, y sin inteligencia artificial, pero con una arquitectura preparada para migrar a web empresarial (PostgreSQL, usuarios/roles) y para integrar un chatbot interno posteriormente.

El sistema debe ser funcional de verdad: persistencia real, CRUD completo, validaciones, relaciones entre entidades y exportaciones válidas. No es una maqueta visual.

### Alcance de esta versión (v1)
- **Incluido:** backend FastAPI + SQLAlchemy + Pydantic + Alembic sobre SQLite; frontend React + TypeScript + Vite + Tailwind + shadcn/ui + React Router + React Flow; los módulos A–G; exportaciones Excel/CSV/JSON/PDF/Markdown; respaldo y restauración; datos ficticios de demostración; documentación y pruebas básicas.
- **Excluido (preparado pero no implementado):** inteligencia artificial / chatbot; autenticación, usuarios, roles y permisos; despliegue multiusuario en la nube; BPMN 2.0 completo.

### Convenciones
- Idioma de la interfaz: español.
- Los indicadores y reportes se calculan siempre a partir de datos reales de la base de datos.
- Los datos de demostración son ficticios y están claramente separados de datos reales (no se mezclan).

---

## Glosario de estados

- **Estado de levantamiento de proceso:** `borrador`, `en_levantamiento`, `documentado`, `pendiente_validacion`, `validado`, `preparado_chatbot`.
- **Estado de oportunidad de mejora:** `identificado`, `en_evaluacion`, `aprobado`, `en_implementacion`, `implementado`, `descartado`.
- **Estado de contenido de conocimiento:** `borrador`, `pendiente_validacion`, `validado`, `publicable`, `desactualizado`.
- **Tipos de actividad:** `manual`, `automatizada`, `revision`, `aprobacion`, `comunicacion`, `decision`, `espera`.
- **Prioridad de mejora:** `baja`, `media`, `alta`, `critica`.

---

## Requisitos

### Requisito 1 — Gestión de procesos (CRUD y ciclo de vida)
**Historia:** Como analista de procesos, quiero crear, consultar, editar, eliminar y duplicar procesos con una ficha estructurada, para levantar y mantener la información de forma ordenada.

#### Criterios de aceptación
1. CUANDO el usuario crea un proceso ENTONCES el sistema DEBERÁ asignar un código identificador automático único (ej. `PRH-0001`) y persistirlo.
2. CUANDO el usuario guarda un proceso en estado `borrador` ENTONCES el sistema NO DEBERÁ exigir que todos los campos estén completos; solo el nombre es obligatorio.
3. CUANDO el usuario edita un proceso ENTONCES el sistema DEBERÁ actualizar la fecha de última actualización automáticamente.
4. CUANDO el usuario elimina un proceso ENTONCES el sistema DEBERÁ usar eliminación controlada (soft delete) y las entidades hijas dependientes DEBERÁN quedar inaccesibles sin romper integridad referencial.
5. CUANDO el usuario duplica un proceso ENTONCES el sistema DEBERÁ copiar la ficha, sus actividades, decisiones, entradas/salidas y problemas con un nuevo código y estado `borrador`, sin copiar el historial de versiones.
6. CUANDO el usuario reabre la aplicación ENTONCES el sistema DEBERÁ conservar todos los datos previamente guardados.

### Requisito 2 — Ficha de levantamiento estructurada
**Historia:** Como analista, quiero una ficha dividida en secciones (identificación, contexto, actividades, decisiones, problemas, observaciones), para documentar sin formularios excesivamente largos.

#### Criterios de aceptación
1. CUANDO el usuario abre la ficha ENTONCES el sistema DEBERÁ presentar el formulario dividido en pestañas o secciones.
2. El sistema DEBERÁ capturar los campos de **Identificación**: nombre, código automático, área responsable, categoría, descripción, objetivo, responsable principal, participantes, frecuencia, estado de levantamiento, fecha de creación, fecha de última actualización.
3. El sistema DEBERÁ capturar los campos de **Contexto**: evento iniciador, requisitos previos, entradas necesarias, sistemas/plataformas, documentos relacionados, resultado esperado, salidas generadas, usuario/área destinataria.
4. CUANDO el usuario deja campos vacíos en estado borrador ENTONCES el sistema DEBERÁ permitir guardar y continuar después.
5. CUANDO el usuario intenta pasar un proceso a `documentado` o superior ENTONCES el sistema DEBERÁ validar que los campos mínimos definidos estén completos e informar qué falta.

### Requisito 3 — Actividades del proceso
**Historia:** Como analista, quiero registrar múltiples actividades por proceso con sus atributos y orden, para describir el flujo de trabajo.

#### Criterios de aceptación
1. CUANDO el usuario agrega una actividad ENTONCES el sistema DEBERÁ capturar: nombre, descripción, orden de ejecución, responsable/rol, área, tipo de actividad, entrada requerida, resultado generado, sistema utilizado, tiempo estimado (opcional), observaciones.
2. El sistema DEBERÁ permitir reordenar, editar y eliminar actividades.
3. CUANDO el tipo de actividad es `decision` ENTONCES el sistema DEBERÁ permitir asociarla a una decisión del proceso.
4. El sistema DEBERÁ mantener la relación uno-a-muchos entre proceso y actividades con integridad referencial.

### Requisito 4 — Decisiones y problemas detectados
**Historia:** Como analista, quiero registrar decisiones (con condiciones y resultados posibles) y problemas detectados, para capturar la lógica y las deficiencias del proceso.

#### Criterios de aceptación
1. CUANDO el usuario registra una decisión ENTONCES el sistema DEBERÁ capturar la pregunta/condición y una lista de resultados posibles (ej. "Sí" → ..., "No" → ...).
2. CUANDO el usuario registra un problema ENTONCES el sistema DEBERÁ capturar su categoría (redundancia, proceso manual, demora, cuello de botella, duplicidad, falta de estandarización, comunicación, información dispersa, falta de documentación, digitalización, otros), descripción y actividad relacionada opcional.
3. El sistema DEBERÁ mantener relaciones uno-a-muchos entre proceso y decisiones, y entre proceso y problemas.

### Requisito 5 — Modelamiento visual (flujograma con React Flow)
**Historia:** Como analista, quiero un editor visual de flujogramas integrado con las actividades registradas, para representar el proceso sin reingresar datos.

#### Criterios de aceptación
1. El sistema DEBERÁ permitir crear, editar, eliminar y mover nodos; conectar y modificar conexiones; hacer zoom y organizar el diagrama.
2. El sistema DEBERÁ ofrecer los tipos de nodo: inicio, fin, actividad, decisión, documento, sistema externo.
3. CUANDO el usuario pulsa "Generar flujograma" ENTONCES el sistema DEBERÁ construir un diagrama inicial a partir de las actividades (ordenadas) y decisiones registradas en la ficha, enlazando los nodos de actividad a su registro de actividad.
4. CUANDO el usuario guarda el diagrama ENTONCES el sistema DEBERÁ persistir posiciones, nodos, conexiones y etiquetas, conservando la relación `nodo ↔ actividad/decisión`.
5. CUANDO una actividad asociada cambia de nombre ENTONCES el sistema DEBERÁ poder actualizar la etiqueta del nodo correspondiente.
6. Las conexiones salientes de un nodo de decisión DEBERÁN poder llevar etiqueta (ej. "Sí"/"No").
7. El sistema DEBERÁ permitir exportar el diagrama (imagen PNG y/o su definición JSON).
8. El sistema PODRÁ representar swimlanes por área si resulta viable, sin bloquear la v1 si no lo es.

### Requisito 6 — Análisis y oportunidades de mejora
**Historia:** Como analista, quiero registrar oportunidades de mejora por proceso con su clasificación y estado, para gestionar el análisis sin recomendaciones automáticas.

#### Criterios de aceptación
1. CUANDO el usuario crea una oportunidad ENTONCES el sistema DEBERÁ capturar: problema identificado, descripción, causa, efecto, actividad relacionada (opcional), propuesta de mejora, beneficio esperado, prioridad, estado de implementación, observaciones.
2. El sistema DEBERÁ permitir filtrar oportunidades por categoría, prioridad y estado.
3. El sistema NO DEBERÁ generar recomendaciones mediante IA.

### Requisito 7 — Base de conocimiento
**Historia:** Como analista, quiero registrar contenidos de conocimiento vinculados a procesos y fuentes, para preparar información que luego consuma un chatbot interno.

#### Criterios de aceptación
1. CUANDO el usuario crea un contenido ENTONCES el sistema DEBERÁ capturar: título, categoría, proceso relacionado, pregunta/tema, respuesta/explicación, instrucciones paso a paso, responsable de la información, documento/fuente de respaldo, fecha de creación, fecha de revisión, estado de validación, observaciones.
2. El sistema DEBERÁ permitir marcar contenido como "pendiente de confirmación" y distinguir información documentada de datos sin confirmar.
3. CUANDO el usuario intenta marcar un contenido como `publicable` ENTONCES el sistema DEBERÁ permitirlo solo si cumple las condiciones de validación (estado `validado` y campos mínimos presentes), informando el motivo si no procede.
4. El sistema DEBERÁ ofrecer búsqueda y filtros por categoría, proceso y estado.
5. CUANDO el usuario exporta contenidos seleccionados ENTONCES el sistema DEBERÁ generar JSON, CSV, Excel y Markdown conservando proceso relacionado, fuente, fecha de actualización y estado de validación.

### Requisito 8 — Dashboard con indicadores reales
**Historia:** Como jefatura/analista, quiero un dashboard con indicadores calculados desde la base de datos, para ver el avance del levantamiento.

#### Criterios de aceptación
1. El sistema DEBERÁ mostrar: total de procesos, en levantamiento, documentados, pendientes de validación, validados, preparados para chatbot, oportunidades de mejora identificadas y contenidos de conocimiento registrados.
2. El sistema DEBERÁ mostrar gráfico de procesos por estado y por área, resumen de oportunidades, actividad reciente y procesos pendientes de revisión.
3. Todos los indicadores DEBERÁN calcularse desde datos reales, no estáticos.

### Requisito 9 — Indicadores y reportes exportables
**Historia:** Como jefatura, quiero una sección de indicadores con filtros y exportación a Excel y PDF, para generar reportes.

#### Criterios de aceptación
1. El sistema DEBERÁ calcular: total de procesos, % documentados, % validados, procesos por estado, cantidad de oportunidades, cantidad de contenidos, % de contenidos validados e información pendiente de completar.
2. El sistema DEBERÁ permitir filtrar por área, categoría, estado, responsable y fecha.
3. El sistema DEBERÁ exportar reportes en Excel y PDF.
4. El sistema NO DEBERÁ presentar indicadores de productividad o reducción de tiempos sin datos reales que los sustenten.

### Requisito 10 — Historial y versiones
**Historia:** Como analista, quiero un historial de cambios y versiones por proceso, para auditar y consultar estados anteriores.

#### Criterios de aceptación
1. CUANDO cambia el estado o campos relevantes de un proceso ENTONCES el sistema DEBERÁ registrar fecha, cambios realizados, estado anterior y nuevo, observaciones y número de versión.
2. El sistema DEBERÁ permitir consultar versiones anteriores del proceso.
3. CUANDO un proceso se modifica ENTONCES el sistema DEBERÁ poder señalar qué contenidos de conocimiento relacionados requieren revisión (candidatos a `desactualizado`).

### Requisito 11 — Persistencia, respaldo y seguridad local
**Historia:** Como usuario, quiero que mis datos persistan de forma confiable y pueda respaldar/restaurar, para no perder información.

#### Criterios de aceptación
1. El sistema DEBERÁ persistir en SQLite con migraciones Alembic.
2. El sistema DEBERÁ validar datos de entrada y manejar errores devolviendo mensajes claros.
3. El sistema DEBERÁ permitir crear un respaldo de la base de datos y restaurarlo mediante un procedimiento documentado.
4. El sistema DEBERÁ proteger frente a eliminación accidental (soft delete + confirmación).
5. El sistema NO DEBERÁ almacenar credenciales en el código ni enviar información a servicios externos.
6. La configuración DEBERÁ centralizarse mediante variables de entorno (sin acoplar a una ruta fija de un computador).

### Requisito 12 — Navegación, listado y detalle
**Historia:** Como usuario, quiero navegación lateral clara, listado filtrable de procesos y páginas de detalle con pestañas, para trabajar con productividad.

#### Criterios de aceptación
1. El sistema DEBERÁ ofrecer navegación lateral: Dashboard, Procesos, Levantamiento, Flujogramas, Análisis y mejoras, Base de conocimiento, Indicadores, Historial, Configuración.
2. El listado de procesos DEBERÁ mostrar nombre, área, responsable, estado, fecha de actualización y acciones, con búsqueda y filtros.
3. La página de detalle de un proceso DEBERÁ tener pestañas: Resumen, Levantamiento, Actividades, Flujograma, Análisis, Documentación, Conocimiento, Historial.
4. El sistema DEBERÁ mostrar notificaciones de éxito y error, y estados visuales diferenciados, con diseño responsive.

### Requisito 13 — Preparación para evolución futura
**Historia:** Como arquitecto, quiero que el sistema quede listo para crecer, para añadir IA, usuarios/roles y PostgreSQL sin reconstruir.

#### Criterios de aceptación
1. La capa de persistencia DEBERÁ ser compatible con PostgreSQL (tipos y patrones neutrales, sin SQL específico de SQLite en la lógica de negocio).
2. El modelo DEBERÁ permitir añadir después usuarios, roles y permisos sin reescribir las entidades de dominio.
3. La arquitectura DEBERÁ separar claramente frontend, API, lógica de negocio (servicios), modelos de datos y persistencia.
4. El sistema NO DEBERÁ implementar IA en esta versión, pero las exportaciones de conocimiento DEBERÁN producir un formato consumible por un chatbot.

### Requisito 14 — Calidad, documentación y pruebas
**Historia:** Como responsable del proyecto, quiero entregables documentados y pruebas básicas, para instalar, ejecutar y confiar en la aplicación.

#### Criterios de aceptación
1. El sistema NO DEBERÁ incluir botones decorativos sin funcionalidad; la UI DEBERÁ ser consistente entre módulos.
2. El proyecto DEBERÁ incluir README con instrucciones de instalación y ejecución de frontend y backend, archivo de configuración de ejemplo, y documentación de arquitectura y modelo de datos.
3. El proyecto DEBERÁ incluir un comando/seed para inicializar la base de datos con datos ficticios de demostración.
4. El proyecto DEBERÁ incluir pruebas básicas automatizadas de backend (CRUD, validaciones, generación de flujograma, exportaciones) y DEBERÁN pasar.
5. El proyecto DEBERÁ incluir un procedimiento de respaldo y restauración documentado.
