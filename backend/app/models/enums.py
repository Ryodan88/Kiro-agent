"""Enumeraciones del dominio.

Se definen como ``str, Enum`` para serializarse de forma legible y guardarse
como texto en la base de datos (portable entre SQLite y PostgreSQL). Cada enum
expone ``values()`` para construir restricciones CHECK en las migraciones.
"""

from enum import StrEnum


class BaseStrEnum(StrEnum):
    @classmethod
    def values(cls) -> list[str]:
        return [member.value for member in cls]


class ProcessStatus(BaseStrEnum):
    """Estado del levantamiento de un proceso."""

    BORRADOR = "borrador"
    EN_LEVANTAMIENTO = "en_levantamiento"
    DOCUMENTADO = "documentado"
    PENDIENTE_VALIDACION = "pendiente_validacion"
    VALIDADO = "validado"
    PREPARADO_CHATBOT = "preparado_chatbot"


class ActivityType(BaseStrEnum):
    """Tipo de actividad dentro de un proceso."""

    MANUAL = "manual"
    AUTOMATIZADA = "automatizada"
    REVISION = "revision"
    APROBACION = "aprobacion"
    COMUNICACION = "comunicacion"
    DECISION = "decision"
    ESPERA = "espera"


class ProblemCategory(BaseStrEnum):
    """Categorias de problemas detectados en un proceso."""

    REDUNDANCIA = "redundancia"
    PROCESO_MANUAL = "proceso_manual"
    DEMORA = "demora"
    CUELLO_DE_BOTELLA = "cuello_de_botella"
    DUPLICIDAD = "duplicidad"
    FALTA_ESTANDARIZACION = "falta_estandarizacion"
    COMUNICACION = "comunicacion"
    INFORMACION_DISPERSA = "informacion_dispersa"
    FALTA_DOCUMENTACION = "falta_documentacion"
    DIGITALIZACION = "digitalizacion"
    OTROS = "otros"


class ImprovementPriority(BaseStrEnum):
    """Prioridad de una oportunidad de mejora."""

    BAJA = "baja"
    MEDIA = "media"
    ALTA = "alta"
    CRITICA = "critica"


class ImprovementStatus(BaseStrEnum):
    """Estado de implementacion de una oportunidad de mejora."""

    IDENTIFICADO = "identificado"
    EN_EVALUACION = "en_evaluacion"
    APROBADO = "aprobado"
    EN_IMPLEMENTACION = "en_implementacion"
    IMPLEMENTADO = "implementado"
    DESCARTADO = "descartado"


class KnowledgeStatus(BaseStrEnum):
    """Estado de un contenido de la base de conocimiento."""

    BORRADOR = "borrador"
    PENDIENTE_VALIDACION = "pendiente_validacion"
    VALIDADO = "validado"
    PUBLICABLE = "publicable"
    DESACTUALIZADO = "desactualizado"


class DiagramNodeType(BaseStrEnum):
    """Tipos de nodo del flujograma (notacion simplificada tipo BPMN)."""

    INICIO = "inicio"
    FIN = "fin"
    ACTIVIDAD = "actividad"
    DECISION = "decision"
    DOCUMENTO = "documento"
    SISTEMA_EXTERNO = "sistema_externo"


class AuditAction(BaseStrEnum):
    """Accion registrada en el log de auditoria."""

    CREATE = "create"
    UPDATE = "update"
    DELETE = "delete"
    STATUS_CHANGE = "status_change"


class TaskPriority(BaseStrEnum):
    """Prioridad de una tarea del panel diario."""

    BAJA = "baja"
    MEDIA = "media"
    ALTA = "alta"


class TaskStatus(BaseStrEnum):
    """Estado de una tarea del panel diario."""

    PENDIENTE = "pendiente"
    EN_PROGRESO = "en_progreso"
    COMPLETADA = "completada"
