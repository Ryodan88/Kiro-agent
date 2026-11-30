// Hooks de datos para la base de conocimiento.
import { api } from "@/lib/api";
import type { KnowledgeEntry } from "@/types";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

export interface KnowledgeFilters {
  q?: string;
  category?: string;
  status?: string;
}

export function useKnowledgeList(filters: KnowledgeFilters) {
  return useQuery({
    queryKey: ["knowledge", filters],
    queryFn: async () => (await api.get<KnowledgeEntry[]>("/api/knowledge", { params: filters })).data,
  });
}

export function useKnowledgeMutations() {
  const qc = useQueryClient();
  const invalidate = () => {
    qc.invalidateQueries({ queryKey: ["knowledge"] });
    qc.invalidateQueries({ queryKey: ["dashboard"] });
  };
  const create = useMutation({
    mutationFn: async (payload: Record<string, unknown>) =>
      (await api.post("/api/knowledge", payload)).data,
    onSuccess: invalidate,
  });
  const update = useMutation({
    mutationFn: async ({ id, payload }: { id: number; payload: Record<string, unknown> }) =>
      (await api.put(`/api/knowledge/${id}`, payload)).data,
    onSuccess: invalidate,
  });
  const remove = useMutation({
    mutationFn: async (id: number) => api.delete(`/api/knowledge/${id}`),
    onSuccess: invalidate,
  });
  const publish = useMutation({
    mutationFn: async (id: number) => (await api.post(`/api/knowledge/${id}/publish`)).data,
    onSuccess: invalidate,
  });
  return { create, update, remove, publish };
}

/** Descarga un archivo desde una respuesta binaria de la API. */
export async function downloadBlob(url: string, method: "get" | "post", body?: unknown) {
  const res = await api.request({ url, method, data: body, responseType: "blob" });
  const disposition = res.headers["content-disposition"] ?? "";
  const match = /filename="?([^"]+)"?/.exec(disposition);
  const filename = match?.[1] ?? "export";
  const link = document.createElement("a");
  const href = URL.createObjectURL(res.data as Blob);
  link.href = href;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  link.remove();
  URL.revokeObjectURL(href);
}
