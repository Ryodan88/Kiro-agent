// Mini calendario del mes. Marca los días que tienen tareas con fecha.
// Al hacer clic en un día, avisa al formulario de arriba para rellenar la fecha
// (no crea la tarea directamente: así se puede elegir prioridad y proceso).
import { Card } from "@/components/common/ui";
import type { Task } from "@/types";
import { ChevronLeft, ChevronRight } from "lucide-react";
import { useMemo, useState } from "react";

const WEEKDAYS = ["L", "M", "X", "J", "V", "S", "D"];
const MONTHS = [
  "enero", "febrero", "marzo", "abril", "mayo", "junio",
  "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre",
];

// Fecha local -> "YYYY-MM-DD" (sin desfase de zona horaria).
function toKey(d: Date): string {
  const y = d.getFullYear();
  const m = String(d.getMonth() + 1).padStart(2, "0");
  const day = String(d.getDate()).padStart(2, "0");
  return `${y}-${m}-${day}`;
}

export function MiniCalendar({
  tasks,
  selectedDate,
  onPickDay,
}: {
  tasks: Task[];
  selectedDate: string;
  onPickDay: (dateKey: string) => void;
}) {
  const today = new Date();
  const [cursor, setCursor] = useState(new Date(today.getFullYear(), today.getMonth(), 1));

  // Cuántas tareas (pendientes) hay por día.
  const countByDay = useMemo(() => {
    const map: Record<string, number> = {};
    for (const t of tasks) {
      if (t.due_date && t.status !== "completada") {
        const key = t.due_date.slice(0, 10);
        map[key] = (map[key] ?? 0) + 1;
      }
    }
    return map;
  }, [tasks]);

  // Construye la grilla del mes (empezando en lunes).
  const cells = useMemo(() => {
    const year = cursor.getFullYear();
    const month = cursor.getMonth();
    const first = new Date(year, month, 1);
    const lead = (first.getDay() + 6) % 7; // lunes = 0
    const daysInMonth = new Date(year, month + 1, 0).getDate();
    const out: (Date | null)[] = [];
    for (let i = 0; i < lead; i++) out.push(null);
    for (let d = 1; d <= daysInMonth; d++) out.push(new Date(year, month, d));
    return out;
  }, [cursor]);

  const todayKey = toKey(today);

  return (
    <Card>
      <div className="mb-3 flex items-center justify-between">
        <h3 className="text-sm font-semibold uppercase tracking-wide text-slate-500">Calendario</h3>
        <div className="flex items-center gap-2">
          <button
            onClick={() => setCursor(new Date(cursor.getFullYear(), cursor.getMonth() - 1, 1))}
            title="Mes anterior"
            className="rounded-md p-1 text-slate-400 hover:bg-slate-100 hover:text-slate-700"
          >
            <ChevronLeft className="h-4 w-4" />
          </button>
          <span className="w-32 text-center text-sm font-medium capitalize text-slate-700">
            {MONTHS[cursor.getMonth()]} {cursor.getFullYear()}
          </span>
          <button
            onClick={() => setCursor(new Date(cursor.getFullYear(), cursor.getMonth() + 1, 1))}
            title="Mes siguiente"
            className="rounded-md p-1 text-slate-400 hover:bg-slate-100 hover:text-slate-700"
          >
            <ChevronRight className="h-4 w-4" />
          </button>
        </div>
      </div>

      <div className="grid grid-cols-7 gap-1 text-center text-xs text-slate-400">
        {WEEKDAYS.map((w) => (
          <div key={w} className="py-1 font-medium">
            {w}
          </div>
        ))}
        {cells.map((date, i) => {
          if (!date) return <div key={`empty-${i}`} />;
          const key = toKey(date);
          const count = countByDay[key] ?? 0;
          const isToday = key === todayKey;
          const isSelected = key === selectedDate;
          return (
            <button
              key={key}
              onClick={() => onPickDay(key)}
              title={count > 0 ? `${count} tarea(s) · usar este día` : "Usar este día en el formulario"}
              className={`relative flex h-9 flex-col items-center justify-center rounded-lg text-sm transition ${
                isSelected
                  ? "bg-brand-500 text-white"
                  : isToday
                  ? "bg-brand-500/15 font-semibold text-brand-700"
                  : "text-slate-600 hover:bg-slate-100"
              }`}
            >
              {date.getDate()}
              {count > 0 && (
                <span
                  className={`absolute bottom-1 h-1.5 w-1.5 rounded-full ${
                    isSelected ? "bg-white" : "bg-brand-500"
                  }`}
                />
              )}
            </button>
          );
        })}
      </div>

      <p className="mt-3 text-xs text-slate-400">
        Haz clic en un día para ponerlo en el formulario de tareas.
      </p>
    </Card>
  );
}
