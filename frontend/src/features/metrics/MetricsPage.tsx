// Indicadores y reportes con filtros y exportación a Excel/PDF.
import { useToast } from "@/components/common/Toast";
import { Button, Card, Select, Spinner } from "@/components/common/ui";
import { PageHeader } from "@/components/layout/Shell";
import { api, errorMessage } from "@/lib/api";
import { STATUS_LABELS, STATUS_ORDER } from "@/lib/labels";
import { downloadBlob } from "@/features/knowledge/hooks";
import { useAreas } from "@/features/processes/hooks";
import type { ProcessStatus, ReportMetrics } from "@/types";
import { useQuery } from "@tanstack/react-query";
import { Download } from "lucide-react";
import { useState } from "react";

export function MetricsPage() {
  const { notify } = useToast();
  const { data: areas } = useAreas();
  const [areaId, setAreaId] = useState("");
  const [status, setStatus] = useState("");

  const params = {
    area_id: areaId ? Number(areaId) : undefined,
    status: status || undefined,
  };

  const { data, isLoading } = useQuery({
    queryKey: ["report", params],
    queryFn: async () => (await api.get<ReportMetrics>("/api/metrics/report", { params })).data,
  });

  async function handleExport(fmt: "xlsx" | "pdf") {
    const query = new URLSearchParams({ format: fmt });
    if (params.area_id) query.set("area_id", String(params.area_id));
    if (params.status) query.set("status", params.status);
    try {
      await downloadBlob(`/api/metrics/report/export?${query.toString()}`, "get");
      notify("success", `Reporte ${fmt.toUpperCase()} generado.`);
    } catch (e) {
      notify("error", errorMessage(e));
    }
  }

  const cards = data
    ? [
        { label: "Total de procesos", value: data.total_processes },
        { label: "Documentados", value: `${data.pct_documented}%` },
        { label: "Validados", value: `${data.pct_validated}%` },
        { label: "Oportunidades de mejora", value: data.improvements_total },
        { label: "Contenidos de conocimiento", value: data.knowledge_total },
        { label: "Conocimiento validado", value: `${data.pct_knowledge_validated}%` },
        { label: "Información pendiente", value: data.pending_info },
      ]
    : [];

  return (
    <div>
      <PageHeader
        title="Indicadores"
        description="Reportes calculados desde los datos reales."
        actions={
          <>
            <Button variant="secondary" onClick={() => handleExport("xlsx")}>
              <Download className="h-4 w-4" /> Excel
            </Button>
            <Button variant="secondary" onClick={() => handleExport("pdf")}>
              <Download className="h-4 w-4" /> PDF
            </Button>
          </>
        }
      />

      <Card className="mb-4">
        <div className="flex flex-wrap items-end gap-3">
          <Select value={areaId} onChange={(e) => setAreaId(e.target.value)}>
            <option value="">Todas las áreas</option>
            {areas?.map((a) => (
              <option key={a.id} value={a.id}>
                {a.name}
              </option>
            ))}
          </Select>
          <Select value={status} onChange={(e) => setStatus(e.target.value)}>
            <option value="">Todos los estados</option>
            {STATUS_ORDER.map((s) => (
              <option key={s} value={s}>
                {STATUS_LABELS[s]}
              </option>
            ))}
          </Select>
        </div>
      </Card>

      {isLoading || !data ? (
        <Spinner />
      ) : (
        <>
          <div className="grid grid-cols-2 gap-4 md:grid-cols-4">
            {cards.map((c) => (
              <Card key={c.label}>
                <p className="text-sm text-slate-500">{c.label}</p>
                <p className="mt-1 text-2xl font-semibold text-slate-900">{c.value}</p>
              </Card>
            ))}
          </div>

          <Card className="mt-4">
            <h2 className="mb-3 font-medium text-slate-800">Procesos por estado</h2>
            <ul className="divide-y divide-slate-100">
              {STATUS_ORDER.map((s) => (
                <li key={s} className="flex items-center justify-between py-2 text-sm">
                  <span className="text-slate-600">{STATUS_LABELS[s as ProcessStatus]}</span>
                  <span className="font-medium text-slate-800">{data.by_status[s] ?? 0}</span>
                </li>
              ))}
            </ul>
          </Card>
        </>
      )}
    </div>
  );
}
