// Barra lateral de navegacion con las secciones de la aplicacion.
import { Logo } from "@/components/common/Logo";
import {
  BarChart3,
  BookOpen,
  CheckSquare,
  ClipboardList,
  FileText,
  History,
  LayoutDashboard,
  Lightbulb,
  Settings,
  Sparkles,
  Workflow,
} from "lucide-react";
import { NavLink } from "react-router-dom";

const NAV = [
  { to: "/", label: "Dashboard", icon: LayoutDashboard, end: true },
  { to: "/mi-dia", label: "Mi día", icon: CheckSquare },
  { to: "/asistente", label: "Asistente IA", icon: Sparkles },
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
    <aside className="glass-sidebar flex w-60 shrink-0 flex-col rounded-2xl">
      <div className="flex items-center gap-2.5 px-5 py-5">
        <Logo className="h-9 w-9" />
        <div className="leading-tight">
          <span className="block text-base font-semibold tracking-tight text-slate-800">
            ProcessHub
          </span>
          <span className="block text-xs text-slate-500">Gestión de procesos</span>
        </div>
      </div>
      <nav className="flex flex-1 flex-col gap-0.5 px-3">
        {NAV.map(({ to, label, icon: Icon, end }) => (
          <NavLink
            key={to}
            to={to}
            end={end}
            className={({ isActive }) =>
              `flex items-center gap-3 rounded-xl px-3 py-2 text-sm font-medium transition ${
                isActive
                  ? "bg-brand-500/15 text-brand-700 shadow-sm"
                  : "text-slate-600 hover:bg-white/60 hover:text-slate-900"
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
