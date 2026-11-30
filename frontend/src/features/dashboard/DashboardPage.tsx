// Tablero principal con indicadores calculados desde datos reales.
import { PageHeader } from "@/components/layout/Shell";
import { StatusBadge } from "@/components/common/StatusBadge";
import { Card, EmptyState, Spinner } from "@/components/common/ui";
import { api } from "@/lib/api";
import { STATUS_LABELS, STATUS_ORDER, formatDate } from "@/lib/labels";
import type { DashboardMetrics } from "@/types";
import { useQuery } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import {
  Bar,
  BarChart,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

const PIE_COLORS = ["#12b76a", "#039855", "#6ce9a6", "#0ea5e9", "#f59e0b", "#8b5cf6"];

export function DashboardPage() {
  const { data, isLoading, isError } = useQuery({
    queryKey: ["dashboard"],
    queryFn: async () => (await api.get<DashboardMetrics>("/api/metrics/dashboard")).data,
  });

  if (isLoading) return <Spinner />;
  if (isError || !data)
    return <EmptyState title="No se pudieron cargar los indicadores" hint="Revisa que el backend esté en ejecución." />;

  const statusData = STATUS_ORDER.map((s) => ({
    name: STATUS_LABELS[s],
    value: data.by_status[s] ?? 0,
  }));

  const cards = [
    { label: "Procesos registrados", value: data.total_processes },
    { label: "En levantamiento", value: data.by_status.en_levantamiento },
    { label: "Documentados", value: data.by_status.documentado },
    { label: "Pendientes de validación", value: data.by_status.pendiente_validacion },
    { label: "Validados", value: data.by_status.validado },
    { label: "Preparados para chatbot", value: data.by_status.preparado_chatbot },
    { label: "Oportunidades de mejora", value: data.improvements_total },
    { label: "Contenidos de conocimiento", value: data.knowledge_total },
  ];

  return (
    <div>
      <PageHeader
        title="Dashboard"
        description="Visión general del levantamiento de procesos."
      />

      <div className="grid grid-cols-2 gap-4 md:grid-cols-4">
        {cards.map((c) => (
          <Card key={c.label}>
            <p className="text-sm text-slate-500">{c.label}</p>
            <p className="mt-1 text-3xl font-semibold text-slate-900">{c.value}</p>
          </Card>
        ))}
      </div>

      <div className="mt-6 grid grid-cols-1 gap-4 lg:grid-cols-2">
        <Card>
          <h2 className="mb-4 font-medium text-slate-800">Procesos por estado</h2>
          {data.total_processes === 0 ? (
            <EmptyState title="Aún no hay procesos" />
          ) : (
            <ResponsiveContainer width="100%" height={240}>
              <BarChart data={statusData} margin={{ left: -20 }}>
                <XAxis dataKey="name" hide />
                <YAxis allowDecimals={false} />
                <Tooltip />
                <Bar dataKey="value" fill="#12b76a" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          )}
        </Card>

        <Card>
          <h2 className="mb-4 font-medium text-slate-800">Procesos por área</h2>
          {data.by_area.length === 0 ? (
            <EmptyState title="Aún no hay procesos" />
          ) : (
            <ResponsiveContainer width="100%" height={240}>
              <PieChart>
                <Pie
                  data={data.by_area}
                  dataKey="count"
                  nameKey="area"
                  cx="50%"
                  cy="50%"
                  outerRadius={90}
                  label={(e) => `${e.area} (${e.count})`}
                >
                  {data.by_area.map((_, i) => (
                    <Cell key={i} fill={PIE_COLORS[i % PIE_COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          )}
        </Card>
      </div>

      <div className="mt-6 grid grid-cols-1 gap-4 lg:grid-cols-2">
        <Card>
          <h2 className="mb-3 font-medium text-slate-800">Actividad reciente</h2>
          {data.recent_processes.length === 0 ? (
            <p className="text-sm text-slate-500">Sin actividad todavía.</p>
          ) : (
            <ul className="divide-y divide-slate-100">
              {data.recent_processes.map((p) => (
                <li key={p.id} className="flex items-center justify-between py-2.5">
                  <Link to={`/procesos/${p.id}`} className="text-sm text-slate-700 hover:text-brand-700">
                    <span className="font-mono text-xs text-slate-400">{p.code}</span>{" "}
                    {p.name}
                  </Link>
                  <div className="flex items-center gap-3">
                    <StatusBadge status={p.status} />
                    <span className="text-xs text-slate-400">{formatDate(p.updated_at)}</span>
                  </div>
                </li>
              ))}
            </ul>
          )}
        </Card>

        <Card>
          <h2 className="mb-3 font-medium text-slate-800">Pendientes de revisión</h2>
          {data.pending_review.length === 0 ? (
            <p className="text-sm text-slate-500">No hay procesos pendientes de validación.</p>
          ) : (
            <ul className="divide-y divide-slate-100">
              {data.pending_review.map((p) => (
                <li key={p.id} className="py-2.5">
                  <Link to={`/procesos/${p.id}`} className="text-sm text-slate-700 hover:text-brand-700">
                    <span className="font-mono text-xs text-slate-400">{p.code}</span> {p.name}
                  </Link>
                </li>
              ))}
            </ul>
          )}
        </Card>
      </div>
    </div>
  );
}

