// Hooks para el asistente de IA.
import { api } from "@/lib/api";
import type { Process } from "@/types";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

export interface AiStatus {
  enabled: boolean;
  model: string | null;
}

export function useAiStatus() {
  return useQuery({
    queryKey: ["ai-status"],
    queryFn: async () => (await api.get<AiStatus>("/api/ai/status")).data,
    staleTime: 60_000,
  });
}

export function useCreateProcessFromText() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (description: string) =>
      (await api.post<Process>("/api/ai/create-process", { description })).data,
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["processes"] });
      qc.invalidateQueries({ queryKey: ["dashboard"] });
    },
  });
}
