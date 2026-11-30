# Modelo de datos de ProcessHub

Base de datos relacional. En esta versión funciona sobre SQLite y es compatible
con PostgreSQL. Todas las entidades del dominio tienen `id` (clave primaria),
`created_at` y `updated_at`; los procesos además tienen `deleted_at` (borrado
lógico). Los campos de tipo "estado"/"tipo" se guardan como texto con
restricciones CHECK que limitan sus valores válidos.

## Entidades

### Area
Área organizacional (p. ej. Recursos Humanos).
- `name` (único), `description`.
- Relación: 1─N con **Process**.

### Process
Ficha central de un proceso.
- Identificación: `code` (único, `PRH-####`), `name`, `area_id`, `category`,
  `description`, `objective`, `main_responsible`, `frequency`, `status`,
  `current_version`.
- Contexto: `trigger_event`, `prerequisites`, `required_inputs`, `systems`,
  `expected_result`, `target_user_area`, `observations`.
- Relaciones 1─N: participantes, actividades, decisiones, entradas, salidas,
  problemas, oportunidades de mejora, documentos, conocimiento, versiones.
- Relación 1─1: diagrama (flujograma).

### ProcessParticipant
Persona o rol que participa en un proceso. `name`, `role`.

### Activity
Actividad del proceso. `name`, `description`, `order_index`,
`responsible_role`, `area`, `type` (manual/automatizada/revisión/aprobación/
comunicación/decisión/espera), `required_input`, `generated_output`,
`system_used`, `estimated_time`, `observations`. Puede referenciar una
**Decision** (`decision_id`).

### Decision / DecisionOutcome
Punto de decisión (`question`, `description`) con varios **resultados posibles**
(`label` como "Sí"/"No", `result_description`, actividad siguiente opcional).

### ProcessInput / ProcessOutput
Entradas y salidas del proceso. `name`, `description`, `source`/`destination`.

### Problem
Problema detectado. `category` (redundancia, demora, cuello de botella,
duplicidad, etc.), `description`, actividad relacionada opcional.

### ImprovementOpportunity
Oportunidad de mejora. `problem_statement`, `description`, `cause`, `effect`,
`proposal`, `expected_benefit`, `priority` (baja/media/alta/crítica), `status`
(identificado→…→implementado/descartado), actividad relacionada opcional.

### Document
Documento o fuente de respaldo. `title`, `source_ref`, `description`.

### KnowledgeEntry / KnowledgeStep
Contenido de conocimiento. `title`, `category`, proceso relacionado,
`topic_question`, `answer_explanation`, `info_responsible`, documento/fuente,
`review_date`, `status` (borrador/pendiente/validado/publicable/desactualizado),
`pending_confirmation`. Tiene **pasos ordenados** (`KnowledgeStep`).

### ProcessDiagram / DiagramNode / DiagramEdge
Flujograma asociado 1─1 a un proceso. Se guarda normalizado:
- **DiagramNode:** `node_key`, `type` (inicio/fin/actividad/decisión/documento/
  sistema externo), `label`, posición (`pos_x`, `pos_y`), y referencia opcional
  a su actividad/decisión.
- **DiagramEdge:** `source_key`, `target_key`, `label` (p. ej. "Sí"/"No").

### ProcessVersion
Instantánea histórica de un proceso. `version_number`, `snapshot` (JSON del
estado), `change_summary`, `previous_status`, `new_status`, `observations`.

### Validation
Registro genérico de validaciones (`entity_type` + `entity_id`, `validated_by`,
`validated_at`, `result`, `notes`). Usado al publicar conocimiento.

### AuditLog
Bitácora de cambios (`entity_type`, `entity_id`, `action`, `changes` en JSON).

## Diagrama de relaciones (resumen)

```
Area 1──N Process
Process 1──N {Participant, Activity, Decision, Input, Output, Problem,
              Improvement, Document, Knowledge, ProcessVersion}
Process 1──1 ProcessDiagram 1──N {DiagramNode, DiagramEdge}
Decision 1──N DecisionOutcome
Activity 0..1── Decision        (actividad de tipo decisión)
DiagramNode 0..1── Activity/Decision  (el nodo referencia su origen)
KnowledgeEntry 1──N KnowledgeStep ; KnowledgeEntry 0..1── Document
Validation / AuditLog → referencia genérica (entity_type + entity_id)
```

## Reglas e integridad

- Unicidad: `Area.name`, `Process.code`.
- Índices en `Process.code`, `Process.status`, `Process.area_id` y las claves
  foráneas de las entidades hijas.
- Restricciones CHECK para los valores de enumeración (estados y tipos).
- Las entidades hijas se eliminan en cascada con su proceso; el proceso usa
  borrado lógico (`deleted_at`).
