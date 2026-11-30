// Barra lateral de navegacion con las secciones de la aplicacion.
import {
  BarChart3,
  BookOpen,
  ClipboardList,
  FileText,
  History,
  LayoutDashboard,
  Lightbulb,
  Settings,
  Workflow,
} from "lucide-react";
import { NavLink } from "react-router-dom";

const NAV = [
  { to: "/", label: "Dashboard", icon: LayoutDashboard, end: true },
  { to: "/procesos", label: "Procesos", icon: FileText },
  { to: "/levantamiento", label: "Levantamiento", icon: ClipboardList },
  { to: "/flujogramas", label: "Flujogramas", icon: Workflow },
  { to: "/analisis", label: "Análisis y mejoras", icon: Lightbulb },
  { to: "/conocimiento", label: "Base de conocimiento", icon: BookOpen },
  { to: "/indicadores", label: "Indicadores", icon: BarChart3 },
  { to: "/historial", label: "Historial", icon: History },
  { to: "/configuracion", label: "Configuración", icon: Settings },
];

export function Sidebar() {
  return (
    <aside className="flex w-60 shrink-0 flex-col border-r border-slate-200 bg-white">
      <div className="flex items-center gap-2 px-5 py-5">
        <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-brand-600 text-sm font-bold text-white">
          P
        </div>
        <span className="text-lg font-semibold tracking-tight">ProcessHub</span>
      </div>
      <nav className="flex flex-1 flex-col gap-0.5 px-3">
        {NAV.map(({ to, label, icon: Icon, end }) => (
          <NavLink
            key={to}
            to={to}
            end={end}
            className={({ isActive }) =>
              `flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium transition ${
                isActive
                  ? "bg-brand-50 text-brand-700"
                  : "text-slate-600 hover:bg-slate-100 hover:text-slate-900"
              }`
            }
          >
            <Icon className="h-4 w-4" />
            {label}
          </NavLink>
        ))}
      </nav>
      <div className="px-5 py-4 text-xs text-slate-400">Versión local · v0.1</div>
    </aside>
  );
}
