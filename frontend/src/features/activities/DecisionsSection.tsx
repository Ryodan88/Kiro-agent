// Gestión de decisiones de un proceso: pregunta + ramas de resultado (Sí/No/…).
import { useToast } from "@/components/common/Toast";
import { Button, Card, EmptyState, Field, Input, Spinner } from "@/components/common/ui";
import { errorMessage } from "@/lib/api";
import { useDecisionMutations, useDecisions } from "@/features/processes/featureHooks";
import { Plus, Trash2, X } from "lucide-react";
import { useState } from "react";

interface OutcomeDraft {
  label: string;
  result_description: string;
}

export function DecisionsSection({ processId }: { processId: number }) {
  const { notify } = useToast();
  const { data: decisions, isLoading } = useDecisions(processId);
  const { create, remove } = useDecisionMutations(processId);

  const [showForm, setShowForm] = useState(false);
  const [question, setQuestion] = useState("");
  const [outcomes, setOutcomes] = useState<OutcomeDraft[]>([
    { label: "Sí", result_description: "" },
    { label: "No", result_description: "" },
  ]);

  function updateOutcome(i: number, field: keyof OutcomeDraft, value: string) {
    setOutcomes((prev) => prev.map((o, idx) => (idx === i ? { ...o, [field]: value } : o)));
  }

  function addOutcome() {
    setOutcomes((prev) => [...prev, { label: "", result_description: "" }]);
  }

  function removeOutcome(i: number) {
    setOutcomes((prev) => prev.filter((_, idx) => idx !== i));
  }

  function resetForm() {
    setQuestion("");
    setOutcomes([
      { label: "Sí", result_description: "" },
      { label: "No", result_description: "" },
    ]);
    setShowForm(false);
  }

  async function handleAdd(e: React.FormEvent) {
    e.preventDefault();
    if (!question.trim()) {
      notify("error", "Escribe la pregunta o condición de la decisión.");
      return;
    }
    const cleanOutcomes = outcomes
      .filter((o) => o.label.trim())
      .map((o) => ({
        label: o.label.trim(),
        result_description: o.result_description.trim() || null,
      }));
    if (cleanOutcomes.length < 2) {
      notify("error", "Una decisión necesita al menos dos resultados (por ejemplo, Sí y No).");
      return;
    }
    try {
      await create.mutateAsync({ question: question.trim(), outcomes: cleanOutcomes });
      notify("success", "Decisión agregada.");
      resetForm();
    } catch (err) {
      notify("error", errorMessage(err));
    }
  }

  async function handleDelete(id: number) {
    if (!window.confirm("¿Eliminar esta decisión?")) return;
    try {
      await remove.mutateAsync(id);
      notify("success", "Decisión eliminada.");
    } catch (err) {
      notify("error", errorMessage(err));
    }
  }

  return (
    <Card>
      <div className="mb-3 flex items-center justify-between">
        <div>
          <h3 className="font-medium text-slate-800">Decisiones</h3>
          <p className="text-xs text-slate-500">
            Puntos donde el proceso se bifurca (por ejemplo: ¿se aprueba? → Sí / No).
          </p>
        </div>
        <Button variant={showForm ? "secondary" : "primary"} onClick={() => setShowForm((s) => !s)}>
          <Plus className="h-4 w-4" /> {showForm ? "Cerrar" : "Nueva decisión"}
        </Button>
      </div>

      {showForm && (
        <form onSubmit={handleAdd} className="mb-4 flex flex-col gap-3 rounded-xl bg-white/40 p-4">
          <Field label="Pregunta o condición *">
            <Input
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              placeholder="Ej. ¿La solicitud cumple los requisitos?"
            />
          </Field>

          <div className="flex flex-col gap-2">
            <span className="text-sm font-medium text-slate-700">Resultados posibles</span>
            {outcomes.map((o, i) => (
              <div key={i} className="flex items-center gap-2">
                <Input
                  value={o.label}
                  onChange={(e) => updateOutcome(i, "label", e.target.value)}
                  placeholder="Etiqueta (Ej. Sí)"
                  className="w-32"
                />
                <Input
                  value={o.result_description}
                  onChange={(e) => updateOutcome(i, "result_description", e.target.value)}
                  placeholder="Qué ocurre en este caso (opcional)"
                  className="flex-1"
                />
                {outcomes.length > 2 && (
                  <button
                    type="button"
                    onClick={() => removeOutcome(i)}
                    className="rounded-md p-1.5 text-slate-400 hover:bg-red-50 hover:text-red-600"
                    title="Quitar resultado"
                  >
                    <X className="h-4 w-4" />
                  </button>
                )}
              </div>
            ))}
            <button
              type="button"
              onClick={addOutcome}
              className="self-start text-sm font-medium text-brand-700 hover:underline"
            >
              + Agregar otro resultado
            </button>
          </div>

          <div className="flex justify-end gap-2">
            <Button type="button" variant="secondary" onClick={resetForm}>
              Cancelar
            </Button>
            <Button type="submit" disabled={create.isPending}>
              {create.isPending ? "Guardando…" : "Guardar decisión"}
            </Button>
          </div>
        </form>
      )}

      {isLoading ? (
        <Spinner />
      ) : !decisions || decisions.length === 0 ? (
        <EmptyState
          title="Sin decisiones todavía"
          hint="Agrega los puntos donde el proceso se bifurca."
        />
      ) : (
        <ul className="flex flex-col gap-3">
          {decisions.map((d) => (
            <li key={d.id} className="rounded-xl border border-white/50 bg-white/40 p-3">
              <div className="flex items-start justify-between gap-3">
                <div className="flex-1">
                  <p className="font-medium text-slate-800">{d.question}</p>
                  <div className="mt-2 flex flex-wrap gap-2">
                    {d.outcomes.map((o) => (
                      <span
                        key={o.id}
                        className="rounded-full bg-brand-500/15 px-2.5 py-0.5 text-xs text-brand-700"
                        title={o.result_description ?? undefined}
                      >
                        {o.label}
                        {o.result_description ? ` → ${o.result_description}` : ""}
                      </span>
                    ))}
                  </div>
                </div>
                <button
                  onClick={() => handleDelete(d.id)}
                  className="rounded-md p-1.5 text-slate-400 hover:bg-red-50 hover:text-red-600"
                  title="Eliminar"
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
