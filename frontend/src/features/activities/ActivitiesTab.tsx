// Pestaña de actividades: listar, agregar y eliminar actividades del proceso.
import { useToast } from "@/components/common/Toast";
import { Button, Card, EmptyState, Field, Input, Select, Spinner, Textarea } from "@/components/common/ui";
import { errorMessage } from "@/lib/api";
import { ACTIVITY_TYPE_LABELS, ACTIVITY_TYPE_ORDER } from "@/lib/labels";
import {
  useActivities,
  useActivityMutations,
} from "@/features/processes/featureHooks";
import { DecisionsSection } from "@/features/activities/DecisionsSection";
import type { ActivityType } from "@/types";
import { Plus, Trash2 } from "lucide-react";
import { useState } from "react";

export function ActivitiesTab({ processId }: { processId: number }) {
  const { notify } = useToast();
  const { data: activities, isLoading } = useActivities(processId);
  const { create, remove } = useActivityMutations(processId);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({
    name: "",
    type: "manual" as ActivityType,
    responsible_role: "",
    description: "",
    estimated_time: "",
  });

  async function handleAdd(e: React.FormEvent) {
    e.preventDefault();
    if (!form.name.trim()) {
      notify("error", "El nombre de la actividad es obligatorio.");
      return;
    }
    try {
      await create.mutateAsync({
        name: form.name.trim(),
        type: form.type,
        responsible_role: form.responsible_role || null,
        description: form.description || null,
        estimated_time: form.estimated_time || null,
      });
      notify("success", "Actividad agregada.");
      setForm({ name: "", type: "manual", responsible_role: "", description: "", estimated_time: "" });
      setShowForm(false);
    } catch (err) {
      notify("error", errorMessage(err));
    }
  }

  async function handleDelete(id: number) {
    if (!window.confirm("¿Eliminar esta actividad?")) return;
    try {
      await remove.mutateAsync(id);
      notify("success", "Actividad eliminada.");
    } catch (err) {
      notify("error", errorMessage(err));
    }
  }

  if (isLoading) return <Spinner />;

  return (
    <div className="flex flex-col gap-4">
      <div className="flex justify-end">
        <Button onClick={() => setShowForm((s) => !s)} variant={showForm ? "secondary" : "primary"}>
          <Plus className="h-4 w-4" /> {showForm ? "Cerrar" : "Agregar actividad"}
        </Button>
      </div>

      {showForm && (
        <Card>
          <form onSubmit={handleAdd} className="grid grid-cols-1 gap-4 md:grid-cols-2">
            <Field label="Nombre *">
              <Input value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} />
            </Field>
            <Field label="Tipo de actividad">
              <Select
                value={form.type}
                onChange={(e) => setForm({ ...form, type: e.target.value as ActivityType })}
              >
                {ACTIVITY_TYPE_ORDER.map((t) => (
                  <option key={t} value={t}>
                    {ACTIVITY_TYPE_LABELS[t]}
                  </option>
                ))}
              </Select>
            </Field>
            <Field label="Responsable o rol">
              <Input
                value={form.responsible_role}
                onChange={(e) => setForm({ ...form, responsible_role: e.target.value })}
              />
            </Field>
            <Field label="Tiempo estimado">
              <Input
                value={form.estimated_time}
                onChange={(e) => setForm({ ...form, estimated_time: e.target.value })}
                placeholder="Ej. 2 horas"
              />
            </Field>
            <div className="md:col-span-2">
              <Field label="Descripción">
                <Textarea
                  value={form.description}
                  onChange={(e) => setForm({ ...form, description: e.target.value })}
                />
              </Field>
            </div>
            <div className="md:col-span-2 flex justify-end">
              <Button type="submit" disabled={create.isPending}>
                {create.isPending ? "Guardando…" : "Guardar actividad"}
              </Button>
            </div>
          </form>
        </Card>
      )}

      {!activities || activities.length === 0 ? (
        <EmptyState title="Aún no hay actividades" hint="Agrega la primera actividad del proceso." />
      ) : (
        <Card className="p-0">
          <ol className="divide-y divide-slate-100">
            {activities.map((a) => (
              <li key={a.id} className="flex items-start justify-between gap-4 px-4 py-3">
                <div className="flex items-start gap-3">
                  <span className="mt-0.5 flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-brand-50 text-xs font-semibold text-brand-700">
                    {a.order_index}
                  </span>
                  <div>
                    <p className="font-medium text-slate-800">{a.name}</p>
                    <p className="text-xs text-slate-500">
                      {ACTIVITY_TYPE_LABELS[a.type]}
                      {a.responsible_role ? ` · ${a.responsible_role}` : ""}
                      {a.estimated_time ? ` · ${a.estimated_time}` : ""}
                    </p>
                    {a.description && <p className="mt-1 text-sm text-slate-600">{a.description}</p>}
                  </div>
                </div>
                <button
                  title="Eliminar"
                  onClick={() => handleDelete(a.id)}
                  className="rounded-md p-1.5 text-slate-400 hover:bg-red-50 hover:text-red-600"
                >
                  <Trash2 className="h-4 w-4" />
                </button>
              </li>
            ))}
          </ol>
        </Card>
      )}

      <DecisionsSection processId={processId} />
    </div>
  );
}
