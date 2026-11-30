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
