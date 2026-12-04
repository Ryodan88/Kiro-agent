// Gráfico de barras: tareas pendientes por prioridad (alta, media, baja).
// Ayuda a decidir qué atacar primero.
import { Card, EmptyState } from "@/components/common/ui";
import type { Task, TaskPriority } from "@/types";
import { Bar, BarChart, Cell, LabelList, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

const ORDER: TaskPriority[] = ["alta", "media", "baja"];
const LABELS: Record<TaskPriority, string> = { alta: "Alta", media: "Media", baja: "Baja" };
const COLORS: Record<TaskPriority, string> = {
  alta: "#ef4444",
  media: "#f59e0b",
  baja: "#94a3b8",
};

export function PriorityChart({ tasks }: { tasks: Task[] }) {
  const pending = tasks.filter((t) => t.status !== "completada");

  const data = ORDER.map((p) => ({
    priority: p,
    name: LABELS[p],
    value: pending.filter((t) => t.priority === p).length,
  }));

  const total = pending.length;

  return (
    <Card>
      <h3 className="mb-1 text-sm font-semibold uppercase tracking-wide text-slate-500">
        Por dónde empezar
      </h3>
      <p className="mb-3 text-xs text-slate-400">
        Tareas pendientes por prioridad ({total} en total).
      </p>
      {total === 0 ? (
        <EmptyState title="Sin tareas pendientes" hint="Agrega tareas para ver su prioridad aquí." />
      ) : (
        <ResponsiveContainer width="100%" height={200}>
          <BarChart data={data} margin={{ top: 16, left: -24, right: 8 }}>
            <XAxis dataKey="name" tickLine={false} axisLine={false} />
            <YAxis allowDecimals={false} tickLine={false} axisLine={false} width={32} />
            <Tooltip
              cursor={{ fill: "rgba(0,0,0,0.04)" }}
              formatter={(v: number) => [`${v} tarea(s)`, "Pendientes"]}
            />
            <Bar dataKey="value" radius={[6, 6, 0, 0]}>
              <LabelList dataKey="value" position="top" className="fill-slate-500 text-xs" />
              {data.map((d) => (
                <Cell key={d.priority} fill={COLORS[d.priority]} />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      )}
    </Card>
  );
}
