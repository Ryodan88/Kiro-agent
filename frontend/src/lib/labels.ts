// Etiquetas y estilos para mostrar los estados en espanol.
import type { ProcessStatus } from "@/types";

export const STATUS_LABELS: Record<ProcessStatus, string> = {
  borrador: "Borrador",
  en_levantamiento: "En levantamiento",
  documentado: "Documentado",
  pendiente_validacion: "Pendiente de validación",
  validado: "Validado",
  preparado_chatbot: "Preparado para chatbot",
};

export const STATUS_STYLES: Record<ProcessStatus, string> = {
  borrador: "bg-slate-100 text-slate-700",
  en_levantamiento: "bg-amber-100 text-amber-800",
  documentado: "bg-sky-100 text-sky-800",
  pendiente_validacion: "bg-orange-100 text-orange-800",
  validado: "bg-emerald-100 text-emerald-800",
  preparado_chatbot: "bg-indigo-100 text-indigo-800",
};

export const STATUS_ORDER: ProcessStatus[] = [
  "borrador",
  "en_levantamiento",
  "documentado",
  "pendiente_validacion",
  "validado",
  "preparado_chatbot",
];

/** Formatea una fecha ISO a un formato corto en espanol. */
export function formatDate(iso: string | null | undefined): string {
  if (!iso) return "—";
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return "—";
  return d.toLocaleDateString("es-CL", { year: "numeric", month: "short", day: "numeric" });
}

import type {
  ActivityType,
  DiagramNodeType,
  ImprovementPriority,
  ImprovementStatus,
  ProblemCategory,
} from "@/types";

export const ACTIVITY_TYPE_LABELS: Record<ActivityType, string> = {
  manual: "Manual",
  automatizada: "Automatizada",
  revision: "Revisión",
  aprobacion: "Aprobación",
  comunicacion: "Comunicación",
  decision: "Decisión",
  espera: "Espera",
};

export const PROBLEM_CATEGORY_LABELS: Record<ProblemCategory, string> = {
  redundancia: "Actividades redundantes",
  proceso_manual: "Procesos manuales",
  demora: "Demoras",
  cuello_de_botella: "Cuellos de botella",
  duplicidad: "Duplicidad de información",
  falta_estandarizacion: "Falta de estandarización",
  comunicacion: "Problemas de comunicación",
  informacion_dispersa: "Información dispersa",
  falta_documentacion: "Falta de documentación",
  digitalizacion: "Oportunidades de digitalización",
  otros: "Otros",
};

export const PRIORITY_LABELS: Record<ImprovementPriority, string> = {
  baja: "Baja",
  media: "Media",
  alta: "Alta",
  critica: "Crítica",
};

export const IMPROVEMENT_STATUS_LABELS: Record<ImprovementStatus, string> = {
  identificado: "Identificado",
  en_evaluacion: "En evaluación",
  aprobado: "Aprobado",
  en_implementacion: "En implementación",
  implementado: "Implementado",
  descartado: "Descartado",
};

export const NODE_TYPE_LABELS: Record<DiagramNodeType, string> = {
  inicio: "Inicio",
  fin: "Fin",
  actividad: "Actividad",
  decision: "Decisión",
  documento: "Documento",
  sistema_externo: "Sistema externo",
};

export const ACTIVITY_TYPE_ORDER: ActivityType[] = [
  "manual",
  "automatizada",
  "revision",
  "aprobacion",
  "comunicacion",
  "decision",
  "espera",
];

export const PROBLEM_CATEGORY_ORDER: ProblemCategory[] = [
  "redundancia",
  "proceso_manual",
  "demora",
  "cuello_de_botella",
  "duplicidad",
  "falta_estandarizacion",
  "comunicacion",
  "informacion_dispersa",
  "falta_documentacion",
  "digitalizacion",
  "otros",
];

export const PRIORITY_ORDER: ImprovementPriority[] = ["baja", "media", "alta", "critica"];

export const IMPROVEMENT_STATUS_ORDER: ImprovementStatus[] = [
  "identificado",
  "en_evaluacion",
  "aprobado",
  "en_implementacion",
  "implementado",
  "descartado",
];

import type { KnowledgeStatus } from "@/types";

export const KNOWLEDGE_STATUS_LABELS: Record<KnowledgeStatus, string> = {
  borrador: "Borrador",
  pendiente_validacion: "Pendiente de validación",
  validado: "Validado",
  publicable: "Publicable",
  desactualizado: "Desactualizado",
};

export const KNOWLEDGE_STATUS_STYLES: Record<KnowledgeStatus, string> = {
  borrador: "bg-slate-100 text-slate-700",
  pendiente_validacion: "bg-amber-100 text-amber-800",
  validado: "bg-emerald-100 text-emerald-800",
  publicable: "bg-indigo-100 text-indigo-800",
  desactualizado: "bg-red-100 text-red-800",
};

export const KNOWLEDGE_STATUS_ORDER: KnowledgeStatus[] = [
  "borrador",
  "pendiente_validacion",
  "validado",
  "publicable",
  "desactualizado",
];
