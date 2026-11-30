// Listado de procesos con búsqueda, filtros y acciones.
import { StatusBadge } from "@/components/common/StatusBadge";
import { Button, Card, EmptyState, Input, Select, Spinner } from "@/components/common/ui";
import { useToast } from "@/components/common/Toast";
import { PageHeader } from "@/components/layout/Shell";
import { errorMessage } from "@/lib/api";
import { STATUS_LABELS, STATUS_ORDER, formatDate } from "@/lib/labels";
import {
  useAreas,
  useDeleteProcess,
  useDuplicateProcess,
  useProcesses,
} from "@/features/processes/hooks";
import { Copy, Plus, Trash2 } from "lucide-react";
import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";

export function ProcessListPage() {
  const navigate = useNavigate();
  const { notify } = useToast();
  const [q, setQ] = useState("");
  const [status, setStatus] = useState("");
  const [areaId, setAreaId] = useState("");

  const { data: areas } = useAreas();
  const { data, isLoading } = useProcesses({
    q: q || undefined,
    status: status || undefined,
    area_id: areaId ? Number(areaId) : undefined,
  });

  const del = useDeleteProcess();
  const dup = useDuplicateProcess();

  const areaName = (id: number | null) =>
    id ? areas?.find((a) => a.id === id)?.name ?? "—" : "—";

  async function handleDelete(id: number, name: string) {
    if (!window.confirm(`¿Eliminar el proceso "${name}"? Podrás recuperarlo desde la base de datos.`))
      return;
    try {
      await del.mutateAsync(id);
      notify("success", "Proceso eliminado.");
    } catch (e) {
      notify("error", errorMessage(e));
    }
  }

  async function handleDuplicate(id: number) {
    try {
      const copy = await dup.mutateAsync(id);
      notify("success", `Proceso duplicado como ${copy.code}.`);
    } catch (e) {
      notify("error", errorMessage(e));
    }
  }

  return (
    <div>
      <PageHeader
        title="Procesos"
        description="Listado de procesos levantados."
        actions={
          <Button onClick={() => navigate("/levantamiento")}>
            <Plus className="h-4 w-4" /> Nuevo proceso
          </Button>
        }
      />

      <Card className="mb-4">
        <div className="flex flex-wrap items-end gap-3">
          <div className="flex-1 min-w-[200px]">
            <Input
              placeholder="Buscar por nombre o código…"
              value={q}
              onChange={(e) => setQ(e.target.value)}
              className="w-full"
            />
          </div>
          <Select value={status} onChange={(e) => setStatus(e.target.value)}>
            <option value="">Todos los estados</option>
            {STATUS_ORDER.map((s) => (
              <option key={s} value={s}>
                {STATUS_LABELS[s]}
              </option>
            ))}
          </Select>
          <Select value={areaId} onChange={(e) => setAreaId(e.target.value)}>
            <option value="">Todas las áreas</option>
            {areas?.map((a) => (
              <option key={a.id} value={a.id}>
                {a.name}
              </option>
            ))}
          </Select>
        </div>
      </Card>

      {isLoading ? (
        <Spinner />
      ) : !data || data.items.length === 0 ? (
        <EmptyState
          title="No hay procesos que mostrar"
          hint="Crea tu primer proceso con el botón “Nuevo proceso”."
        />
      ) : (
        <Card className="overflow-hidden p-0">
          <table className="w-full text-sm">
            <thead className="border-b border-white/60 bg-white/40 text-left text-xs uppercase tracking-wide text-slate-500">
              <tr>
                <th className="px-4 py-3">Código</th>
                <th className="px-4 py-3">Nombre</th>
                <th className="px-4 py-3">Área</th>
                <th className="px-4 py-3">Responsable</th>
                <th className="px-4 py-3">Estado</th>
                <th className="px-4 py-3">Actualizado</th>
                <th className="px-4 py-3 text-right">Acciones</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-white/50">
              {data.items.map((p) => (
                <tr key={p.id} className="transition hover:bg-white/50">
                  <td className="px-4 py-3 font-mono text-xs text-slate-500">{p.code}</td>
                  <td className="px-4 py-3">
                    <Link to={`/procesos/${p.id}`} className="font-medium text-slate-800 hover:text-brand-700">
                      {p.name}
                    </Link>
                  </td>
                  <td className="px-4 py-3 text-slate-600">{areaName(p.area_id)}</td>
                  <td className="px-4 py-3 text-slate-600">{p.main_responsible ?? "—"}</td>
                  <td className="px-4 py-3">
                    <StatusBadge status={p.status} />
                  </td>
                  <td className="px-4 py-3 text-slate-500">{formatDate(p.updated_at)}</td>
                  <td className="px-4 py-3">
                    <div className="flex items-center justify-end gap-1">
                      <button
                        title="Duplicar"
                        onClick={() => handleDuplicate(p.id)}
                        className="rounded-md p-1.5 text-slate-500 hover:bg-slate-100 hover:text-slate-800"
                      >
                        <Copy className="h-4 w-4" />
                      </button>
                      <button
                        title="Eliminar"
                        onClick={() => handleDelete(p.id, p.name)}
                        className="rounded-md p-1.5 text-slate-500 hover:bg-red-50 hover:text-red-600"
                      >
                        <Trash2 className="h-4 w-4" />
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          <div className="border-t border-white/50 px-4 py-2 text-xs text-slate-500">
            {data.total} proceso(s)
          </div>
        </Card>
      )}
    </div>
  );
}
