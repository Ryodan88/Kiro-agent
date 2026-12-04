// Página de detalle de un proceso, con pestañas.
import { StatusBadge } from "@/components/common/StatusBadge";
import { useToast } from "@/components/common/Toast";
import { Button, Card, EmptyState, Select, Spinner } from "@/components/common/ui";
import { PageHeader } from "@/components/layout/Shell";
import { errorMessage } from "@/lib/api";
import { STATUS_LABELS, STATUS_ORDER, formatDate } from "@/lib/labels";
import { useAreas, useProcess } from "@/features/processes/hooks";
import { ActivitiesTab } from "@/features/activities/ActivitiesTab";
import { AnalysisTab } from "@/features/analysis/AnalysisTab";
import { DiagramTab } from "@/features/diagram/DiagramTab";
import { HistoryTab } from "@/features/history/HistoryTab";
import { api } from "@/lib/api";
import type { Process, ProcessStatus } from "@/types";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { useNavigate, useParams } from "react-router-dom";

const TABS = [
  "Resumen",
  "Levantamiento",
  "Actividades",
  "Flujograma",
  "Análisis",
  "Documentación",
  "Conocimiento",
  "Historial",
] as const;
type Tab = (typeof TABS)[number];

// Pestañas que se implementan en fases posteriores.
const PENDING_TABS: Record<string, string> = {
  Documentación: "La documentación llega en una fase posterior.",
  Conocimiento: "Gestiona el conocimiento desde la sección “Base de conocimiento” del menú.",
};

export function ProcessDetailPage() {
  const { id } = useParams();
  const processId = Number(id);
  const navigate = useNavigate();
  const { data: process, isLoading } = useProcess(processId);
  const [tab, setTab] = useState<Tab>("Resumen");

  if (isLoading) return <Spinner />;
  if (!process)
    return <EmptyState title="Proceso no encontrado" hint="Puede que haya sido eliminado." />;

  return (
    <div>
      <PageHeader
        title={process.name}
        description={`${process.code} · versión ${process.current_version}`}
        actions={
          <>
            <Button variant="secondary" onClick={() => navigate("/procesos")}>
              Volver al listado
            </Button>
            <Button onClick={() => navigate(`/procesos/${process.id}/editar`)}>
              Editar proceso
            </Button>
          </>
        }
      />

      <div className="mb-5 flex items-center gap-3">
        <StatusBadge status={process.status} />
        <StatusChanger process={process} />
      </div>

      <div className="glass mb-5 flex flex-wrap gap-1 px-2 py-1">
        {TABS.map((t) => (
          <button
            key={t}
            onClick={() => setTab(t)}
            className={`rounded-full px-3.5 py-1.5 text-sm font-medium transition ${
              tab === t
                ? "bg-brand-500/15 text-brand-700"
                : "text-slate-500 hover:bg-white/60 hover:text-slate-800"
            }`}
          >
            {t}
          </button>
        ))}
      </div>

      {tab === "Resumen" && <SummaryTab process={process} />}
      {tab === "Levantamiento" && <IntakeTab process={process} />}
      {tab === "Actividades" && <ActivitiesTab processId={process.id} />}
      {tab === "Flujograma" && <DiagramTab processId={process.id} />}
      {tab === "Análisis" && <AnalysisTab processId={process.id} />}
      {tab === "Historial" && <HistoryTab processId={process.id} />}
      {PENDING_TABS[tab] && <EmptyState title="Disponible próximamente" hint={PENDING_TABS[tab]} />}
    </div>
  );
}

function SummaryTab({ process }: { process: Process }) {
  const { data: areas } = useAreas();
  const area = process.area_id ? areas?.find((a) => a.id === process.area_id)?.name : null;
  const rows: [string, string | null][] = [
    ["Área responsable", area ?? "—"],
    ["Categoría", process.category],
    ["Responsable principal", process.main_responsible],
    ["Frecuencia", process.frequency],
    ["Creado", formatDate(process.created_at)],
    ["Última actualización", formatDate(process.updated_at)],
  ];
  return (
    <div className="grid grid-cols-1 gap-4 lg:grid-cols-3">
      <Card className="lg:col-span-2">
        <h3 className="mb-2 font-medium text-slate-800">Descripción</h3>
        <p className="text-sm text-slate-600">{process.description || "Sin descripción."}</p>
        <h3 className="mb-2 mt-4 font-medium text-slate-800">Objetivo</h3>
        <p className="text-sm text-slate-600">{process.objective || "Sin objetivo definido."}</p>
      </Card>
      <Card>
        <dl className="space-y-3">
          {rows.map(([label, value]) => (
            <div key={label}>
              <dt className="text-xs uppercase tracking-wide text-slate-400">{label}</dt>
              <dd className="text-sm text-slate-700">{value || "—"}</dd>
            </div>
          ))}
        </dl>
      </Card>
    </div>
  );
}

function IntakeTab({ process }: { process: Process }) {
  const fields: [string, string | null][] = [
    ["Evento que inicia el proceso", process.trigger_event],
    ["Requisitos previos", process.prerequisites],
    ["Entradas necesarias", process.required_inputs],
    ["Sistemas o plataformas", process.systems],
    ["Resultado esperado", process.expected_result],
    ["Usuario o área destinataria", process.target_user_area],
    ["Observaciones", process.observations],
  ];
  return (
    <Card>
      <dl className="grid grid-cols-1 gap-4 md:grid-cols-2">
        {fields.map(([label, value]) => (
          <div key={label}>
            <dt className="text-xs uppercase tracking-wide text-slate-400">{label}</dt>
            <dd className="mt-1 text-sm text-slate-700">{value || "—"}</dd>
          </div>
        ))}
      </dl>
    </Card>
  );
}

function StatusChanger({ process }: { process: Process }) {
  const { notify } = useToast();
  const qc = useQueryClient();
  const [value, setValue] = useState<ProcessStatus>(process.status);

  const mutation = useMutation({
    mutationFn: async (status: ProcessStatus) =>
      (await api.post<Process>(`/api/processes/${process.id}/status`, { status })).data,
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["process", process.id] });
      qc.invalidateQueries({ queryKey: ["processes"] });
      qc.invalidateQueries({ queryKey: ["dashboard"] });
      notify("success", "Estado actualizado.");
    },
    onError: (e) => {
      setValue(process.status);
      notify("error", errorMessage(e));
    },
  });

  return (
    <div className="flex items-center gap-2">
      <Select
        value={value}
        onChange={(e) => {
          const next = e.target.value as ProcessStatus;
          setValue(next);
          mutation.mutate(next);
        }}
      >
        {STATUS_ORDER.map((s) => (
          <option key={s} value={s}>
            {STATUS_LABELS[s]}
          </option>
        ))}
      </Select>
      {mutation.isPending && <span className="text-xs text-slate-400">Guardando…</span>}
    </div>
  );
}
