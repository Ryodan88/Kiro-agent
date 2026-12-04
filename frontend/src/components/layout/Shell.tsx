// Estructura general: fondo de pantalla + barra lateral + área de contenido.
import { Sidebar } from "@/components/layout/Sidebar";
import { applySavedBackground } from "@/lib/background";
import { useEffect } from "react";
import { Outlet } from "react-router-dom";

export function Shell() {
  // Aplica el fondo guardado (o el por defecto) al cargar la aplicación.
  useEffect(() => {
    applySavedBackground();
  }, []);

  return (
    <>
      <div className="app-background" />
      <div className="flex h-screen overflow-hidden p-3 gap-3">
        <Sidebar />
        <div className="flex flex-1 flex-col overflow-hidden">
          <Topbar />
          <main className="flex-1 overflow-y-auto">
            <div className="mx-auto max-w-6xl px-2 py-6">
              <Outlet />
            </div>
          </main>
        </div>
      </div>
    </>
  );
}

/** Barra superior de vidrio con el nombre de la aplicación. */
function Topbar() {
  return (
    <header className="glass mb-3 flex items-center gap-2 px-4 py-2.5 text-sm text-slate-500">
      <span className="font-medium text-slate-700">ProcessHub</span>
      <span className="text-slate-300">·</span>
      <span>Gestión de procesos</span>
    </header>
  );
}

/** Encabezado de página reutilizable. */
export function PageHeader({
  title,
  description,
  actions,
}: {
  title: string;
  description?: string;
  actions?: React.ReactNode;
}) {
  return (
    <div className="mb-6 flex items-start justify-between gap-4">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight text-slate-900">{title}</h1>
        {description && <p className="mt-1 text-sm text-slate-500">{description}</p>}
      </div>
      {actions && <div className="flex items-center gap-2">{actions}</div>}
    </div>
  );
}
