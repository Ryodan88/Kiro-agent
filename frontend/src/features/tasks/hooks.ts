// Hooks de datos para las tareas del panel diario.
import { api } from "@/lib/api";
import type { Task } from "@/types";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

export interface TaskFilters {
  status?: string;
  priority?: string;
}

export function useTasks(filters: TaskFilters = {}) {
  return useQuery({
    queryKey: ["tasks", filters],
    queryFn: async () => (await api.get<Task[]>("/api/tasks", { params: filters })).data,
  });
}

export function useTaskMutations() {
  const qc = useQueryClient();
  const invalidate = () => qc.invalidateQueries({ queryKey: ["tasks"] });

  const create = useMutation({
    mutationFn: async (payload: Record<string, unknown>) =>
      (await api.post<Task>("/api/tasks", payload)).data,
    onSuccess: invalidate,
  });
  const update = useMutation({
    mutationFn: async ({ id, payload }: { id: number; payload: Record<string, unknown> }) =>
      (await api.put<Task>(`/api/tasks/${id}`, payload)).data,
    onSuccess: invalidate,
  });
  const remove = useMutation({
    mutationFn: async (id: number) => api.delete(`/api/tasks/${id}`),
    onSuccess: invalidate,
  });
  return { create, update, remove };
}

// --- Notas rápidas ---
import type { Note } from "@/types";

export function useNotes() {
  return useQuery({
    queryKey: ["notes"],
    queryFn: async () => (await api.get<Note[]>("/api/notes")).data,
  });
}

export function useNoteMutations() {
  const qc = useQueryClient();
  const invalidate = () => qc.invalidateQueries({ queryKey: ["notes"] });

  const create = useMutation({
    mutationFn: async (payload: Record<string, unknown>) =>
      (await api.post<Note>("/api/notes", payload)).data,
    onSuccess: invalidate,
  });
  const remove = useMutation({
    mutationFn: async (id: number) => api.delete(`/api/notes/${id}`),
    onSuccess: invalidate,
  });
  return { create, remove };
}
