// Base de conocimiento: listado, creación/edición, publicación y exportación.
import { useToast } from "@/components/common/Toast";
import { Button, Card, EmptyState, Field, Input, Select, Spinner, Textarea } from "@/components/common/ui";
import { PageHeader } from "@/components/layout/Shell";
import { errorMessage } from "@/lib/api";
import {
  KNOWLEDGE_STATUS_LABELS,
  KNOWLEDGE_STATUS_ORDER,
  KNOWLEDGE_STATUS_STYLES,
  formatDate,
} from "@/lib/labels";
import { downloadBlob, useKnowledgeList, useKnowledgeMutations } from "@/features/knowledge/hooks";
import { useProcesses } from "@/features/processes/hooks";
import type { KnowledgeEntry, KnowledgeStatus } from "@/types";
import { CheckCircle2, Download, Pencil, Plus, Trash2 } from "lucide-react";
import { useState } from "react";

const EXPORT_FORMATS = [
  { fmt: "json", label: "JSON" },
  { fmt: "csv", label: "CSV" },
  { fmt: "xlsx", label: "Excel" },
  { fmt: "md", label: "Markdown" },
];

export function KnowledgePage() {
  const { notify } = useToast();
  const [q, setQ] = useState("");
  const [statusFilter, setStatusFilter] = useState("");
  const [editing, setEditing] = useState<KnowledgeEntry | "new" | null>(null);

  const { data, isLoading } = useKnowledgeList({
    q: q || undefined,
    status: statusFilter || undefined,
  });
  const { remove, publish } = useKnowledgeMutations();

  async function handlePublish(id: number) {
    try {
      await publish.mutateAsync(id);
      notify("success", "Contenido marcado como publicable.");
    } catch (e) {
      notify("error", errorMessage(e));
    }
  }

  async function handleDelete(id: number) {
    if (!window.confirm("¿Eliminar este contenido de conocimiento?")) return;
    try {
      await remove.mutateAsync(id);
      notify("success", "Contenido eliminado.");
    } catch (e) {
      notify("error", errorMessage(e));
    }
  }

  async function handleExport(fmt: string) {
    try {
      await downloadBlob(`/api/knowledge/export?format=${fmt}`, "post", { ids: [] });
      notify("success", `Exportación ${fmt.toUpperCase()} generada.`);
    } catch (e) {
      notify("error", errorMessage(e));
    }
  }

  return (
    <div>
      <PageHeader
        title="Base de conocimiento"
        description="Contenidos preparados para un futuro chatbot interno."
        actions={<Button onClick={() => setEditing("new")}><Plus className="h-4 w-4" /> Nuevo contenido</Button>}
      />

      <Card className="mb-4">
        <div className="flex flex-wrap items-end gap-3">
          <div className="flex-1 min-w-[200px]">
            <Input
              placeholder="Buscar por título, pregunta o respuesta…"
              value={q}
              onChange={(e) => setQ(e.target.value)}
              className="w-full"
            />
          </div>
          <Select value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)}>
            <option value="">Todos los estados</option>
            {KNOWLEDGE_STATUS_ORDER.map((s) => (
              <option key={s} value={s}>
                {KNOWLEDGE_STATUS_LABELS[s]}
              </option>
            ))}
          </Select>
          <div className="flex items-center gap-1">
            <span className="text-sm text-slate-500">Exportar:</span>
            {EXPORT_FORMATS.map((f) => (
              <Button key={f.fmt} variant="secondary" onClick={() => handleExport(f.fmt)}>
                <Download className="h-3.5 w-3.5" /> {f.label}
              </Button>
            ))}
          </div>
        </div>
      </Card>

      {isLoading ? (
        <Spinner />
      ) : !data || data.length === 0 ? (
        <EmptyState title="Aún no hay contenidos" hint="Crea el primero con “Nuevo contenido”." />
      ) : (
        <div className="grid grid-cols-1 gap-3">
          {data.map((entry) => (
            <Card key={entry.id}>
              <div className="flex items-start justify-between gap-4">
                <div className="flex-1">
                  <div className="flex items-center gap-2">
                    <h3 className="font-medium text-slate-800">{entry.title}</h3>
                    <span className={`rounded-full px-2 py-0.5 text-xs ${KNOWLEDGE_STATUS_STYLES[entry.status]}`}>
                      {KNOWLEDGE_STATUS_LABELS[entry.status]}
                    </span>
                    {entry.pending_confirmation && (
                      <span className="rounded-full bg-orange-100 px-2 py-0.5 text-xs text-orange-800">
                        Pendiente de confirmación
                      </span>
                    )}
                  </div>
                  {entry.topic_question && (
                    <p className="mt-1 text-sm text-slate-600">{entry.topic_question}</p>
                  )}
                  <p className="mt-1 text-xs text-slate-400">
                    Actualizado {formatDate(entry.updated_at)}
                    {entry.category ? ` · ${entry.category}` : ""}
                  </p>
                </div>
                <div className="flex items-center gap-1">
                  {entry.status === "validado" && (
                    <button
                      title="Publicar"
                      onClick={() => handlePublish(entry.id)}
                      className="rounded-md p-1.5 text-emerald-600 hover:bg-emerald-50"
                    >
                      <CheckCircle2 className="h-4 w-4" />
                    </button>
                  )}
                  <button
                    title="Editar"
                    onClick={() => setEditing(entry)}
                    className="rounded-md p-1.5 text-slate-500 hover:bg-slate-100"
                  >
                    <Pencil className="h-4 w-4" />
                  </button>
                  <button
                    title="Eliminar"
                    onClick={() => handleDelete(entry.id)}
                    className="rounded-md p-1.5 text-slate-400 hover:bg-red-50 hover:text-red-600"
                  >
                    <Trash2 className="h-4 w-4" />
                  </button>
                </div>
              </div>
            </Card>
          ))}
        </div>
      )}

      {editing && <KnowledgeEditor entry={editing === "new" ? null : editing} onClose={() => setEditing(null)} />}
    </div>
  );
}

function KnowledgeEditor({ entry, onClose }: { entry: KnowledgeEntry | null; onClose: () => void }) {
  const { notify } = useToast();
  const { create, update } = useKnowledgeMutations();
  const { data: processes } = useProcesses({});
  const [form, setForm] = useState({
    title: entry?.title ?? "",
    category: entry?.category ?? "",
    process_id: entry?.process_id ? String(entry.process_id) : "",
    topic_question: entry?.topic_question ?? "",
    answer_explanation: entry?.answer_explanation ?? "",
    info_responsible: entry?.info_responsible ?? "",
    status: (entry?.status ?? "borrador") as KnowledgeStatus,
    pending_confirmation: entry?.pending_confirmation ?? false,
    steps: (entry?.steps ?? []).map((s) => s.text).join("\n"),
  });

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!form.title.trim()) {
      notify("error", "El título es obligatorio.");
      return;
    }
    const steps = form.steps
      .split("\n")
      .map((t) => t.trim())
      .filter(Boolean)
      .map((text, i) => ({ order_index: i + 1, text }));
    const payload: Record<string, unknown> = {
      title: form.title.trim(),
      category: form.category || null,
      process_id: form.process_id ? Number(form.process_id) : null,
      topic_question: form.topic_question || null,
      answer_explanation: form.answer_explanation || null,
      info_responsible: form.info_responsible || null,
      pending_confirmation: form.pending_confirmation,
      steps,
    };
    try {
      if (entry) {
        await update.mutateAsync({ id: entry.id, payload: { ...payload, status: form.status } });
        notify("success", "Contenido actualizado.");
      } else {
        await create.mutateAsync(payload);
        notify("success", "Contenido creado.");
      }
      onClose();
    } catch (err) {
      notify("error", errorMessage(err));
    }
  }

  return (
    <div className="fixed inset-0 z-40 flex items-start justify-center overflow-y-auto bg-slate-900/30 p-4 backdrop-blur-sm">
      <div className="mt-10 w-full max-w-2xl rounded-2xl border border-white/70 bg-white/95 p-6 shadow-glass-lg">
        <h2 className="mb-4 text-lg font-semibold">
          {entry ? "Editar contenido" : "Nuevo contenido"}
        </h2>
        <form onSubmit={handleSubmit} className="grid grid-cols-1 gap-4 md:grid-cols-2">
          <Field label="Título *">
            <Input value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} />
          </Field>
          <Field label="Categoría">
            <Input value={form.category} onChange={(e) => setForm({ ...form, category: e.target.value })} />
          </Field>
          <Field label="Proceso relacionado">
            <Select
              value={form.process_id}
              onChange={(e) => setForm({ ...form, process_id: e.target.value })}
            >
              <option value="">Sin proceso</option>
              {processes?.items.map((p) => (
                <option key={p.id} value={p.id}>
                  {p.code} · {p.name}
                </option>
              ))}
            </Select>
          </Field>
          <Field label="Responsable de la información">
            <Input
              value={form.info_responsible}
              onChange={(e) => setForm({ ...form, info_responsible: e.target.value })}
            />
          </Field>
          <div className="md:col-span-2">
            <Field label="Pregunta o tema">
              <Input
                value={form.topic_question}
                onChange={(e) => setForm({ ...form, topic_question: e.target.value })}
              />
            </Field>
          </div>
          <div className="md:col-span-2">
            <Field label="Respuesta o explicación">
              <Textarea
                value={form.answer_explanation}
                onChange={(e) => setForm({ ...form, answer_explanation: e.target.value })}
              />
            </Field>
          </div>
          <div className="md:col-span-2">
            <Field label="Instrucciones paso a paso (una por línea)">
              <Textarea value={form.steps} onChange={(e) => setForm({ ...form, steps: e.target.value })} />
            </Field>
          </div>
          {entry && (
            <Field label="Estado">
              <Select
                value={form.status}
                onChange={(e) => setForm({ ...form, status: e.target.value as KnowledgeStatus })}
              >
                {KNOWLEDGE_STATUS_ORDER.map((s) => (
                  <option key={s} value={s}>
                    {KNOWLEDGE_STATUS_LABELS[s]}
                  </option>
                ))}
              </Select>
            </Field>
          )}
          <label className="flex items-center gap-2 text-sm text-slate-700">
            <input
              type="checkbox"
              checked={form.pending_confirmation}
              onChange={(e) => setForm({ ...form, pending_confirmation: e.target.checked })}
            />
            Pendiente de confirmación
          </label>
          <div className="md:col-span-2 flex justify-end gap-2">
            <Button type="button" variant="secondary" onClick={onClose}>
              Cancelar
            </Button>
            <Button type="submit" disabled={create.isPending || update.isPending}>
              Guardar
            </Button>
          </div>
        </form>
      </div>
    </div>
  );
}
