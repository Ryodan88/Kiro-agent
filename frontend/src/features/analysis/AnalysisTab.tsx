// Pestaña de análisis: problemas detectados y oportunidades de mejora.
import { useToast } from "@/components/common/Toast";
import { Button, Card, EmptyState, Field, Input, Select, Spinner } from "@/components/common/ui";
import { errorMessage } from "@/lib/api";
import {
  IMPROVEMENT_STATUS_LABELS,
  IMPROVEMENT_STATUS_ORDER,
  PRIORITY_LABELS,
  PRIORITY_ORDER,
  PROBLEM_CATEGORY_LABELS,
  PROBLEM_CATEGORY_ORDER,
} from "@/lib/labels";
import {
  useImprovementMutations,
  useImprovements,
  useProblemMutations,
  useProblems,
} from "@/features/processes/featureHooks";
import type { ImprovementPriority, ImprovementStatus, ProblemCategory } from "@/types";
import { Plus, Trash2 } from "lucide-react";
import { useState } from "react";

export function AnalysisTab({ processId }: { processId: number }) {
  return (
    <div className="flex flex-col gap-6">
      <ProblemsSection processId={processId} />
      <ImprovementsSection processId={processId} />
    </div>
  );
}

function ProblemsSection({ processId }: { processId: number }) {
  const { notify } = useToast();
  const { data: problems, isLoading } = useProblems(processId);
  const { create, remove } = useProblemMutations(processId);
  const [form, setForm] = useState({ category: "otros" as ProblemCategory, description: "" });

  async function handleAdd(e: React.FormEvent) {
    e.preventDefault();
    if (!form.description.trim()) {
      notify("error", "La descripción del problema es obligatoria.");
      return;
    }
    try {
      await create.mutateAsync({ category: form.category, description: form.description.trim() });
      notify("success", "Problema registrado.");
      setForm({ category: "otros", description: "" });
    } catch (err) {
      notify("error", errorMessage(err));
    }
  }

  return (
    <Card>
      <h3 className="mb-3 font-medium text-slate-800">Problemas detectados</h3>
      <form onSubmit={handleAdd} className="mb-4 grid grid-cols-1 gap-3 md:grid-cols-[220px_1fr_auto] md:items-end">
        <Field label="Categoría">
          <Select
            value={form.category}
            onChange={(e) => setForm({ ...form, category: e.target.value as ProblemCategory })}
          >
            {PROBLEM_CATEGORY_ORDER.map((c) => (
              <option key={c} value={c}>
                {PROBLEM_CATEGORY_LABELS[c]}
              </option>
            ))}
          </Select>
        </Field>
        <Field label="Descripción">
          <Input value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} />
        </Field>
        <Button type="submit" disabled={create.isPending}>
          <Plus className="h-4 w-4" /> Agregar
        </Button>
      </form>

      {isLoading ? (
        <Spinner />
      ) : !problems || problems.length === 0 ? (
        <p className="text-sm text-slate-500">Sin problemas registrados.</p>
      ) : (
        <ul className="divide-y divide-slate-100">
          {problems.map((p) => (
            <li key={p.id} className="flex items-center justify-between py-2.5">
              <div>
                <span className="mr-2 rounded bg-amber-100 px-2 py-0.5 text-xs text-amber-800">
                  {PROBLEM_CATEGORY_LABELS[p.category]}
                </span>
                <span className="text-sm text-slate-700">{p.description}</span>
              </div>
              <button
                onClick={() => remove.mutate(p.id)}
                className="rounded-md p-1.5 text-slate-400 hover:bg-red-50 hover:text-red-600"
              >
                <Trash2 className="h-4 w-4" />
              </button>
            </li>
          ))}
        </ul>
      )}
    </Card>
  );
}

const PRIORITY_STYLES: Record<ImprovementPriority, string> = {
  baja: "bg-slate-100 text-slate-700",
  media: "bg-sky-100 text-sky-800",
  alta: "bg-orange-100 text-orange-800",
  critica: "bg-red-100 text-red-800",
};

function ImprovementsSection({ processId }: { processId: number }) {
  const { notify } = useToast();
  const { data: items, isLoading } = useImprovements(processId);
  const { create, update, remove } = useImprovementMutations(processId);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({
    problem_statement: "",
    proposal: "",
    priority: "media" as ImprovementPriority,
    status: "identificado" as ImprovementStatus,
  });

  async function handleAdd(e: React.FormEvent) {
    e.preventDefault();
    if (!form.problem_statement.trim()) {
      notify("error", "El problema identificado es obligatorio.");
      return;
    }
    try {
      await create.mutateAsync({
        problem_statement: form.problem_statement.trim(),
        proposal: form.proposal || null,
        priority: form.priority,
        status: form.status,
      });
      notify("success", "Oportunidad de mejora registrada.");
      setForm({ problem_statement: "", proposal: "", priority: "media", status: "identificado" });
      setShowForm(false);
    } catch (err) {
      notify("error", errorMessage(err));
    }
  }

  return (
    <Card>
      <div className="mb-3 flex items-center justify-between">
        <h3 className="font-medium text-slate-800">Oportunidades de mejora</h3>
        <Button variant={showForm ? "secondary" : "primary"} onClick={() => setShowForm((s) => !s)}>
          <Plus className="h-4 w-4" /> {showForm ? "Cerrar" : "Nueva oportunidad"}
        </Button>
      </div>

      {showForm && (
        <form onSubmit={handleAdd} className="mb-4 grid grid-cols-1 gap-3 md:grid-cols-2">
          <Field label="Problema identificado *">
            <Input
              value={form.problem_statement}
              onChange={(e) => setForm({ ...form, problem_statement: e.target.value })}
            />
          </Field>
          <Field label="Propuesta de mejora">
            <Input value={form.proposal} onChange={(e) => setForm({ ...form, proposal: e.target.value })} />
          </Field>
          <Field label="Prioridad">
            <Select
              value={form.priority}
              onChange={(e) => setForm({ ...form, priority: e.target.value as ImprovementPriority })}
            >
              {PRIORITY_ORDER.map((p) => (
                <option key={p} value={p}>
                  {PRIORITY_LABELS[p]}
                </option>
              ))}
            </Select>
          </Field>
          <Field label="Estado">
            <Select
              value={form.status}
              onChange={(e) => setForm({ ...form, status: e.target.value as ImprovementStatus })}
            >
              {IMPROVEMENT_STATUS_ORDER.map((s) => (
                <option key={s} value={s}>
                  {IMPROVEMENT_STATUS_LABELS[s]}
                </option>
              ))}
            </Select>
          </Field>
          <div className="md:col-span-2 flex justify-end">
            <Button type="submit" disabled={create.isPending}>
              Guardar
            </Button>
          </div>
        </form>
      )}

      {isLoading ? (
        <Spinner />
      ) : !items || items.length === 0 ? (
        <EmptyState title="Sin oportunidades de mejora" />
      ) : (
        <ul className="divide-y divide-slate-100">
          {items.map((it) => (
            <li key={it.id} className="py-3">
              <div className="flex items-start justify-between gap-3">
                <div className="flex-1">
                  <p className="font-medium text-slate-800">{it.problem_statement}</p>
                  {it.proposal && <p className="text-sm text-slate-600">Propuesta: {it.proposal}</p>}
                  <div className="mt-1.5 flex items-center gap-2">
                    <span className={`rounded-full px-2 py-0.5 text-xs ${PRIORITY_STYLES[it.priority]}`}>
                      {PRIORITY_LABELS[it.priority]}
                    </span>
                    <Select
                      value={it.status}
                      onChange={(e) =>
                        update.mutate({ id: it.id, payload: { status: e.target.value as ImprovementStatus } })
                      }
                    >
                      {IMPROVEMENT_STATUS_ORDER.map((s) => (
                        <option key={s} value={s}>
                          {IMPROVEMENT_STATUS_LABELS[s]}
                        </option>
                      ))}
                    </Select>
                  </div>
                </div>
                <button
                  onClick={() => remove.mutate(it.id)}
                  className="rounded-md p-1.5 text-slate-400 hover:bg-red-50 hover:text-red-600"
                >
                  <Trash2 className="h-4 w-4" />
                </button>
              </div>
            </li>
          ))}
        </ul>
      )}
    </Card>
  );
}
