// Pestaña de historial: versiones del proceso (línea de tiempo).
import { Card, EmptyState, Spinner } from "@/components/common/ui";
import { api } from "@/lib/api";
import { formatDate } from "@/lib/labels";
import type { ProcessVersion } from "@/types";
import { useQuery } from "@tanstack/react-query";

export function HistoryTab({ processId }: { processId: number }) {
  const { data, isLoading } = useQuery({
    queryKey: ["versions", processId],
    queryFn: async () =>
      (await api.get<ProcessVersion[]>(`/api/processes/${processId}/versions`)).data,
  });

  if (isLoading) return <Spinner />;
  if (!data || data.length === 0)
    return (
      <EmptyState
        title="Sin historial todavía"
        hint="El historial se genera al cambiar el estado del proceso."
      />
    );

  return (
    <Card className="p-0">
      <ol className="divide-y divide-slate-100">
        {data.map((v) => (
          <li key={v.id} className="flex items-start gap-3 px-4 py-3">
            <span className="mt-0.5 flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-brand-50 text-xs font-semibold text-brand-700">
              v{v.version_number}
            </span>
            <div>
              <p className="text-sm text-slate-700">{v.change_summary ?? "Cambio registrado"}</p>
              {(v.previous_status || v.new_status) && (
                <p className="text-xs text-slate-500">
                  {v.previous_status ?? "—"} → {v.new_status ?? "—"}
                </p>
              )}
              <p className="text-xs text-slate-400">{formatDate(v.created_at)}</p>
              {v.observations && <p className="mt-1 text-sm text-slate-600">{v.observations}</p>}
            </div>
          </li>
        ))}
      </ol>
    </Card>
  );
}
