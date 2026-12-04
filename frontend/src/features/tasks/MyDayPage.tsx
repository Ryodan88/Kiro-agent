// Panel diario "Mi día": tareas pendientes y notas rápidas del usuario.
// Las tareas pueden vincularse opcionalmente a un proceso.
import { Button, Card, EmptyState, Input, Select, Spinner, Textarea } from "@/components/common/ui";
import { useToast } from "@/components/common/Toast";
import { PageHeader } from "@/components/layout/Shell";
import { errorMessage } from "@/lib/api";
import { formatDate } from "@/lib/labels";
import { useProcesses } from "@/features/processes/hooks";
import { MiniCalendar } from "@/features/tasks/MiniCalendar";
import { PriorityChart } from "@/features/tasks/PriorityChart";
import { useNoteMutations, useNotes, useTaskMutations, useTasks } from "@/features/tasks/hooks";
import type { Note, Task, TaskPriority } from "@/types";
import { Check, Plus, StickyNote, Trash2 } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";

const PRIORITY_LABELS: Record<TaskPriority, string> = {
  baja: "Baja",
  media: "Media",
  alta: "Alta",
};

const PRIORITY_CLASSES: Record<TaskPriority, string> = {
  baja: "bg-slate-100 text-slate-600",
  media: "bg-amber-100 text-amber-700",
  alta: "bg-red-100 text-red-700",
};

export function MyDayPage() {
  const { data: tasks } = useTasks();
  const taskList = tasks ?? [];

  // Fecha elegida en el calendario, compartida con el formulario de tareas.
  const [dueDate, setDueDate] = useState("");
  const formRef = useRef<HTMLDivElement>(null);

  function pickDay(dateKey: string) {
    setDueDate(dateKey);
    // Lleva la vista al formulario para que el usuario complete lo demás.
    formRef.current?.scrollIntoView({ behavior: "smooth", block: "start" });
  }

  return (
    <div>
      <PageHeader title="Mi día" description="Tus tareas pendientes y notas de hoy." />
      <div className="grid grid-cols-1 gap-4 lg:grid-cols-5">
        <div className="flex flex-col gap-4 lg:col-span-3">
          <TasksSection dueDate={dueDate} setDueDate={setDueDate} formRef={formRef} />
        </div>
        <div className="flex flex-col gap-4 lg:col-span-2">
          <PriorityChart tasks={taskList} />
          <MiniCalendar tasks={taskList} selectedDate={dueDate} onPickDay={pickDay} />
          <NotesSection />
        </div>
      </div>
    </div>
  );
}

// ---------------------------------------------------------------- Tareas

function TasksSection({
  dueDate,
  setDueDate,
  formRef,
}: {
  dueDate: string;
  setDueDate: (v: string) => void;
  formRef: React.RefObject<HTMLDivElement>;
}) {
  const { notify } = useToast();
  const { data: tasks, isLoading } = useTasks();
  const { data: processList } = useProcesses({});
  const { create, update, remove } = useTaskMutations();
  const processes = processList?.items ?? [];

  const [title, setTitle] = useState("");
  const [priority, setPriority] = useState<TaskPriority>("media");
  const [processId, setProcessId] = useState("");
  // Resalta el formulario un instante cuando llega una fecha del calendario.
  const [justPicked, setJustPicked] = useState(false);
  useEffect(() => {
    if (!dueDate) return;
    setJustPicked(true);
    const t = setTimeout(() => setJustPicked(false), 1500);
    return () => clearTimeout(t);
  }, [dueDate]);

  const pending = tasks?.filter((t) => t.status !== "completada") ?? [];
  const done = tasks?.filter((t) => t.status === "completada") ?? [];
  const processName = (id: number | null) =>
    id ? processes.find((p) => p.id === id)?.name ?? "Proceso eliminado" : null;

  async function handleAdd(e: React.FormEvent) {
    e.preventDefault();
    if (!title.trim()) {
      notify("error", "Escribe un título para la tarea.");
      return;
    }
    try {
      await create.mutateAsync({
        title: title.trim(),
        priority,
        due_date: dueDate || null,
        process_id: processId ? Number(processId) : null,
      });
      setTitle("");
      setPriority("media");
      setDueDate("");
      setProcessId("");
      notify("success", dueDate ? "Recordatorio agregado para esa fecha." : "Tarea agregada.");
    } catch (err) {
      notify("error", errorMessage(err));
    }
  }

  async function toggleDone(task: Task) {
    const next = task.status === "completada" ? "pendiente" : "completada";
    try {
      await update.mutateAsync({ id: task.id, payload: { status: next } });
    } catch (err) {
      notify("error", errorMessage(err));
    }
  }

  async function changePriority(task: Task, value: TaskPriority) {
    try {
      await update.mutateAsync({ id: task.id, payload: { priority: value } });
    } catch (err) {
      notify("error", errorMessage(err));
    }
  }

  async function handleDelete(task: Task) {
    if (!window.confirm(`¿Eliminar la tarea "${task.title}"?`)) return;
    try {
      await remove.mutateAsync(task.id);
      notify("success", "Tarea eliminada.");
    } catch (err) {
      notify("error", errorMessage(err));
    }
  }

  return (
    <div className="flex flex-col gap-4">
      <div ref={formRef}>
        <Card className={justPicked ? "ring-2 ring-brand-400 transition" : "transition"}>
          <form onSubmit={handleAdd} className="flex flex-col gap-3">
            <Input
              placeholder="¿Qué tienes que hacer?"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
            />
            <div className="flex flex-wrap items-end gap-3">
              <Select value={priority} onChange={(e) => setPriority(e.target.value as TaskPriority)}>
                <option value="baja">Prioridad baja</option>
                <option value="media">Prioridad media</option>
                <option value="alta">Prioridad alta</option>
              </Select>
              <Input type="date" value={dueDate} onChange={(e) => setDueDate(e.target.value)} />
              <Select value={processId} onChange={(e) => setProcessId(e.target.value)}>
                <option value="">Sin proceso</option>
                {processes.map((p) => (
                  <option key={p.id} value={p.id}>
                    {p.name}
                  </option>
                ))}
              </Select>
              <Button type="submit" disabled={create.isPending}>
                <Plus className="h-4 w-4" /> Agregar
              </Button>
            </div>
          </form>
        </Card>
      </div>

      {isLoading ? (
        <Spinner />
      ) : pending.length === 0 && done.length === 0 ? (
        <EmptyState
          title="No tienes tareas todavía"
          hint="Agrega tu primera tarea con el formulario de arriba."
        />
      ) : (
        <>
          <Card>
            <h3 className="mb-3 text-sm font-semibold uppercase tracking-wide text-slate-500">
              Pendientes ({pending.length})
            </h3>
            {pending.length === 0 ? (
              <p className="text-sm text-slate-500">¡Todo hecho por ahora! 🎉</p>
            ) : (
              <ul className="divide-y divide-slate-100">
                {pending.map((task) => (
                  <TaskRow
                    key={task.id}
                    task={task}
                    processName={processName(task.process_id)}
                    onToggle={() => toggleDone(task)}
                    onPriority={(v) => changePriority(task, v)}
                    onDelete={() => handleDelete(task)}
                  />
                ))}
              </ul>
            )}
          </Card>

          {done.length > 0 && (
            <Card>
              <h3 className="mb-3 text-sm font-semibold uppercase tracking-wide text-slate-500">
                Completadas ({done.length})
              </h3>
              <ul className="divide-y divide-slate-100">
                {done.map((task) => (
                  <TaskRow
                    key={task.id}
                    task={task}
                    processName={processName(task.process_id)}
                    onToggle={() => toggleDone(task)}
                    onPriority={(v) => changePriority(task, v)}
                    onDelete={() => handleDelete(task)}
                  />
                ))}
              </ul>
            </Card>
          )}
        </>
      )}
    </div>
  );
}

function TaskRow({
  task,
  processName,
  onToggle,
  onPriority,
  onDelete,
}: {
  task: Task;
  processName: string | null;
  onToggle: () => void;
  onPriority: (value: TaskPriority) => void;
  onDelete: () => void;
}) {
  const done = task.status === "completada";
  return (
    <li className="flex items-center gap-3 py-3">
      <button
        title={done ? "Marcar como pendiente" : "Marcar como completada"}
        onClick={onToggle}
        className={`flex h-6 w-6 shrink-0 items-center justify-center rounded-full border transition ${
          done
            ? "border-emerald-500 bg-emerald-500 text-white"
            : "border-slate-300 text-transparent hover:border-emerald-400"
        }`}
      >
        <Check className="h-4 w-4" />
      </button>

      <div className="min-w-0 flex-1">
        <p className={`text-sm font-medium ${done ? "text-slate-400 line-through" : "text-slate-800"}`}>
          {task.title}
        </p>
        <div className="flex flex-wrap items-center gap-x-3 text-xs text-slate-400">
          {task.due_date && <span>Para el {formatDate(task.due_date)}</span>}
          {processName && task.process_id && (
            <Link
              to={`/procesos/${task.process_id}`}
              className="font-medium text-brand-600 hover:text-brand-700 hover:underline"
            >
              · {processName}
            </Link>
          )}
        </div>
      </div>

      {!done && (
        <select
          value={task.priority}
          onChange={(e) => onPriority(e.target.value as TaskPriority)}
          className={`rounded-full px-2.5 py-1 text-xs font-medium ${PRIORITY_CLASSES[task.priority]}`}
        >
          <option value="baja">{PRIORITY_LABELS.baja}</option>
          <option value="media">{PRIORITY_LABELS.media}</option>
          <option value="alta">{PRIORITY_LABELS.alta}</option>
        </select>
      )}

      <button
        title="Eliminar"
        onClick={onDelete}
        className="rounded-md p-1.5 text-slate-400 hover:bg-red-50 hover:text-red-600"
      >
        <Trash2 className="h-4 w-4" />
      </button>
    </li>
  );
}

// ---------------------------------------------------------------- Notas

function NotesSection() {
  const { notify } = useToast();
  const { data: notes, isLoading } = useNotes();
  const { create, remove } = useNoteMutations();
  const [content, setContent] = useState("");

  async function handleAdd(e: React.FormEvent) {
    e.preventDefault();
    if (!content.trim()) {
      notify("error", "Escribe algo en la nota.");
      return;
    }
    try {
      await create.mutateAsync({ content: content.trim() });
      setContent("");
      notify("success", "Nota guardada.");
    } catch (err) {
      notify("error", errorMessage(err));
    }
  }

  async function handleDelete(note: Note) {
    if (!window.confirm("¿Eliminar esta nota?")) return;
    try {
      await remove.mutateAsync(note.id);
      notify("success", "Nota eliminada.");
    } catch (err) {
      notify("error", errorMessage(err));
    }
  }

  return (
    <Card>
      <h3 className="mb-3 flex items-center gap-2 text-sm font-semibold uppercase tracking-wide text-slate-500">
        <StickyNote className="h-4 w-4" /> Notas rápidas
      </h3>

      <form onSubmit={handleAdd} className="mb-4 flex flex-col gap-2">
        <Textarea
          placeholder="Escribe una nota rápida…"
          value={content}
          onChange={(e) => setContent(e.target.value)}
          rows={3}
        />
        <Button type="submit" disabled={create.isPending} className="self-end">
          <Plus className="h-4 w-4" /> Guardar nota
        </Button>
      </form>

      {isLoading ? (
        <Spinner />
      ) : !notes || notes.length === 0 ? (
        <p className="text-sm text-slate-500">No tienes notas todavía.</p>
      ) : (
        <ul className="flex flex-col gap-2">
          {notes.map((note) => (
            <li
              key={note.id}
              className="group flex items-start gap-2 rounded-lg bg-amber-50 p-3 text-sm text-slate-700"
            >
              <p className="min-w-0 flex-1 whitespace-pre-wrap break-words">{note.content}</p>
              <button
                title="Eliminar nota"
                onClick={() => handleDelete(note)}
                className="rounded-md p-1 text-slate-400 opacity-0 transition hover:bg-red-100 hover:text-red-600 group-hover:opacity-100"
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
