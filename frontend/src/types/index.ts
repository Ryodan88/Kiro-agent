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

export type ActivityType =
  | "manual"
  | "automatizada"
  | "revision"
  | "aprobacion"
  | "comunicacion"
  | "decision"
  | "espera";

export interface Activity {
  id: number;
  process_id: number;
  name: string;
  description: string | null;
  order_index: number;
  responsible_role: string | null;
  area: string | null;
  type: ActivityType;
  required_input: string | null;
  generated_output: string | null;
  system_used: string | null;
  estimated_time: string | null;
  observations: string | null;
  decision_id: number | null;
  created_at: string;
  updated_at: string;
}

export interface DecisionOutcome {
  id: number;
  decision_id: number;
  label: string;
  result_description: string | null;
  next_activity_id: number | null;
}

export interface Decision {
  id: number;
  process_id: number;
  question: string;
  description: string | null;
  outcomes: DecisionOutcome[];
  created_at: string;
  updated_at: string;
}

export type ProblemCategory =
  | "redundancia"
  | "proceso_manual"
  | "demora"
  | "cuello_de_botella"
  | "duplicidad"
  | "falta_estandarizacion"
  | "comunicacion"
  | "informacion_dispersa"
  | "falta_documentacion"
  | "digitalizacion"
  | "otros";

export interface Problem {
  id: number;
  process_id: number;
  category: ProblemCategory;
  description: string;
  activity_id: number | null;
  created_at: string;
  updated_at: string;
}

export type ImprovementPriority = "baja" | "media" | "alta" | "critica";
export type ImprovementStatus =
  | "identificado"
  | "en_evaluacion"
  | "aprobado"
  | "en_implementacion"
  | "implementado"
  | "descartado";

export interface Improvement {
  id: number;
  process_id: number;
  problem_statement: string;
  description: string | null;
  cause: string | null;
  effect: string | null;
  activity_id: number | null;
  proposal: string | null;
  expected_benefit: string | null;
  priority: ImprovementPriority;
  status: ImprovementStatus;
  observations: string | null;
  created_at: string;
  updated_at: string;
}

export type DiagramNodeType =
  | "inicio"
  | "fin"
  | "actividad"
  | "decision"
  | "documento"
  | "sistema_externo";

export interface DiagramNode {
  id?: number;
  node_key: string;
  type: DiagramNodeType;
  label: string | null;
  pos_x: number;
  pos_y: number;
  activity_id: number | null;
  decision_id: number | null;
}

export interface DiagramEdge {
  id?: number;
  source_key: string;
  target_key: string;
  label: string | null;
}

export interface ProcessDiagram {
  process_id: number;
  layout_meta: string | null;
  nodes: DiagramNode[];
  edges: DiagramEdge[];
}

export type KnowledgeStatus =
  | "borrador"
  | "pendiente_validacion"
  | "validado"
  | "publicable"
  | "desactualizado";

export interface KnowledgeStep {
  id?: number;
  order_index: number;
  text: string;
}

export interface KnowledgeEntry {
  id: number;
  process_id: number | null;
  title: string;
  category: string | null;
  topic_question: string | null;
  answer_explanation: string | null;
  info_responsible: string | null;
  document_id: number | null;
  review_date: string | null;
  status: KnowledgeStatus;
  pending_confirmation: boolean;
  observations: string | null;
  steps: KnowledgeStep[];
  created_at: string;
  updated_at: string;
}

export interface ReportMetrics {
  total_processes: number;
  by_status: Record<string, number>;
  pct_documented: number;
  pct_validated: number;
  improvements_total: number;
  knowledge_total: number;
  pct_knowledge_validated: number;
  pending_info: number;
}

export type TaskPriority = "baja" | "media" | "alta";
export type TaskStatus = "pendiente" | "en_progreso" | "completada";

export interface Task {
  id: number;
  title: string;
  notes: string | null;
  due_date: string | null;
  priority: TaskPriority;
  status: TaskStatus;
  completed_at: string | null;
  process_id: number | null;
  created_at: string;
  updated_at: string;
}

export interface Note {
  id: number;
  title: string | null;
  content: string;
  process_id: number | null;
  created_at: string;
  updated_at: string;
}
