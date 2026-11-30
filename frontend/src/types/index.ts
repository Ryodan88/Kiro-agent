// Tipos TypeScript que reflejan los esquemas del backend.

export type ProcessStatus =
  | "borrador"
  | "en_levantamiento"
  | "documentado"
  | "pendiente_validacion"
  | "validado"
  | "preparado_chatbot";

export interface Area {
  id: number;
  name: string;
  description: string | null;
  created_at: string;
  updated_at: string;
}

export interface Process {
  id: number;
  code: string;
  name: string;
  area_id: number | null;
  category: string | null;
  description: string | null;
  objective: string | null;
  main_responsible: string | null;
  frequency: string | null;
  status: ProcessStatus;
  current_version: number;
  trigger_event: string | null;
  prerequisites: string | null;
  required_inputs: string | null;
  systems: string | null;
  expected_result: string | null;
  target_user_area: string | null;
  observations: string | null;
  created_at: string;
  updated_at: string;
}

export interface ProcessList {
  items: Process[];
  total: number;
  offset: number;
  limit: number;
}

export interface ProcessVersion {
  id: number;
  version_number: number;
  change_summary: string | null;
  previous_status: string | null;
  new_status: string | null;
  observations: string | null;
  created_at: string;
}

export interface DashboardMetrics {
  total_processes: number;
  by_status: Record<ProcessStatus, number>;
  by_area: { area: string; count: number }[];
  improvements_total: number;
  improvements_identified: number;
  knowledge_total: number;
  knowledge_validated: number;
  recent_processes: {
    id: number;
    code: string;
    name: string;
    status: ProcessStatus;
    updated_at: string | null;
  }[];
  pending_review: { id: number; code: string; name: string }[];
}
