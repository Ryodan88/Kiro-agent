// Hooks de datos para actividades, decisiones, problemas, mejoras y flujograma.
import { api } from "@/lib/api";
import type {
  Activity,
  Decision,
  Improvement,
  Problem,
  ProcessDiagram,
} from "@/types";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

// --- Actividades ---
export function useActivities(processId: number) {
  return useQuery({
    queryKey: ["activities", processId],
    queryFn: async () =>
      (await api.get<Activity[]>(`/api/processes/${processId}/activities`)).data,
    enabled: Number.isFinite(processId),
  });
}

export function useActivityMutations(processId: number) {
  const qc = useQueryClient();
  const invalidate = () => qc.invalidateQueries({ queryKey: ["activities", processId] });

  const create = useMutation({
    mutationFn: async (payload: Partial<Activity>) =>
      (await api.post(`/api/processes/${processId}/activities`, payload)).data,
    onSuccess: invalidate,
  });
  const update = useMutation({
    mutationFn: async ({ id, payload }: { id: number; payload: Partial<Activity> }) =>
      (await api.put(`/api/activities/${id}`, payload)).data,
    onSuccess: invalidate,
  });
  const remove = useMutation({
    mutationFn: async (id: number) => api.delete(`/api/activities/${id}`),
    onSuccess: invalidate,
  });
  return { create, update, remove };
}

// --- Decisiones ---
export function useDecisions(processId: number) {
  return useQuery({
    queryKey: ["decisions", processId],
    queryFn: async () =>
      (await api.get<Decision[]>(`/api/processes/${processId}/decisions`)).data,
    enabled: Number.isFinite(processId),
  });
}

export function useDecisionMutations(processId: number) {
  const qc = useQueryClient();
  const invalidate = () => qc.invalidateQueries({ queryKey: ["decisions", processId] });
  const create = useMutation({
    mutationFn: async (payload: Record<string, unknown>) =>
      (await api.post(`/api/processes/${processId}/decisions`, payload)).data,
    onSuccess: invalidate,
  });
  const remove = useMutation({
    mutationFn: async (id: number) => api.delete(`/api/decisions/${id}`),
    onSuccess: invalidate,
  });
  return { create, remove };
}

// --- Problemas ---
export function useProblems(processId: number) {
  return useQuery({
    queryKey: ["problems", processId],
    queryFn: async () => (await api.get<Problem[]>(`/api/processes/${processId}/problems`)).data,
    enabled: Number.isFinite(processId),
  });
}

export function useProblemMutations(processId: number) {
  const qc = useQueryClient();
  const invalidate = () => qc.invalidateQueries({ queryKey: ["problems", processId] });
  const create = useMutation({
    mutationFn: async (payload: Partial<Problem>) =>
      (await api.post(`/api/processes/${processId}/problems`, payload)).data,
    onSuccess: invalidate,
  });
  const remove = useMutation({
    mutationFn: async (id: number) => api.delete(`/api/problems/${id}`),
    onSuccess: invalidate,
  });
  return { create, remove };
}

// --- Mejoras ---
export function useImprovements(processId: number) {
  return useQuery({
    queryKey: ["improvements", processId],
    queryFn: async () =>
      (await api.get<Improvement[]>(`/api/processes/${processId}/improvements`)).data,
    enabled: Number.isFinite(processId),
  });
}

export function useImprovementMutations(processId: number) {
  const qc = useQueryClient();
  const invalidate = () => {
    qc.invalidateQueries({ queryKey: ["improvements", processId] });
    qc.invalidateQueries({ queryKey: ["dashboard"] });
  };
  const create = useMutation({
    mutationFn: async (payload: Partial<Improvement>) =>
      (await api.post(`/api/processes/${processId}/improvements`, payload)).data,
    onSuccess: invalidate,
  });
  const update = useMutation({
    mutationFn: async ({ id, payload }: { id: number; payload: Partial<Improvement> }) =>
      (await api.put(`/api/improvements/${id}`, payload)).data,
    onSuccess: invalidate,
  });
  const remove = useMutation({
    mutationFn: async (id: number) => api.delete(`/api/improvements/${id}`),
    onSuccess: invalidate,
  });
  return { create, update, remove };
}

// --- Flujograma ---
export function useDiagram(processId: number) {
  return useQuery({
    queryKey: ["diagram", processId],
    queryFn: async () =>
      (await api.get<ProcessDiagram>(`/api/processes/${processId}/diagram`)).data,
    enabled: Number.isFinite(processId),
  });
}

export function useDiagramMutations(processId: number) {
  const qc = useQueryClient();
  const invalidate = () => qc.invalidateQueries({ queryKey: ["diagram", processId] });
  const save = useMutation({
    mutationFn: async (payload: Pick<ProcessDiagram, "layout_meta" | "nodes" | "edges">) =>
      (await api.put<ProcessDiagram>(`/api/processes/${processId}/diagram`, payload)).data,
    onSuccess: invalidate,
  });
  const generate = useMutation({
    mutationFn: async () =>
      (await api.post<ProcessDiagram>(`/api/processes/${processId}/diagram/generate`)).data,
    onSuccess: invalidate,
  });
  return { save, generate };
}
