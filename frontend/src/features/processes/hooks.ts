// Hooks de datos para procesos y areas (usando TanStack Query).
import { api } from "@/lib/api";
import type { Area, Process, ProcessList } from "@/types";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

export interface ProcessQuery {
  q?: string;
  area_id?: number;
  status?: string;
}

export function useProcesses(params: ProcessQuery) {
  return useQuery({
    queryKey: ["processes", params],
    queryFn: async () => {
      const res = await api.get<ProcessList>("/api/processes", { params });
      return res.data;
    },
  });
}

export function useProcess(id: number) {
  return useQuery({
    queryKey: ["process", id],
    queryFn: async () => (await api.get<Process>(`/api/processes/${id}`)).data,
    enabled: Number.isFinite(id),
  });
}

export function useAreas() {
  return useQuery({
    queryKey: ["areas"],
    queryFn: async () => (await api.get<Area[]>("/api/areas")).data,
  });
}

export function useCreateProcess() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (payload: Partial<Process>) =>
      (await api.post<Process>("/api/processes", payload)).data,
    onSuccess: () => invalidateProcesses(qc),
  });
}

export function useUpdateProcess(id: number) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (payload: Partial<Process>) =>
      (await api.put<Process>(`/api/processes/${id}`, payload)).data,
    onSuccess: () => {
      invalidateProcesses(qc);
      qc.invalidateQueries({ queryKey: ["process", id] });
    },
  });
}

export function useDeleteProcess() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (id: number) => api.delete(`/api/processes/${id}`),
    onSuccess: () => invalidateProcesses(qc),
  });
}

export function useDuplicateProcess() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (id: number) =>
      (await api.post<Process>(`/api/processes/${id}/duplicate`)).data,
    onSuccess: () => invalidateProcesses(qc),
  });
}

function invalidateProcesses(qc: ReturnType<typeof useQueryClient>) {
  qc.invalidateQueries({ queryKey: ["processes"] });
  qc.invalidateQueries({ queryKey: ["dashboard"] });
}
