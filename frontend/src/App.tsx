// Definición de rutas de la aplicación.
import { Shell } from "@/components/layout/Shell";
import { PlaceholderPage } from "@/features/common/PlaceholderPage";
import { DashboardPage } from "@/features/dashboard/DashboardPage";
import { IntakePage } from "@/features/intake/IntakePage";
import { ProcessDetailPage } from "@/features/processes/ProcessDetailPage";
import { ProcessListPage } from "@/features/processes/ProcessListPage";
import { EmptyState } from "@/components/common/ui";
import { PageHeader } from "@/components/layout/Shell";
import { Link, Route, Routes } from "react-router-dom";

// Sugerencia para funciones que viven dentro de cada proceso (flujograma, análisis).
function FeatureHint({ title, feature }: { title: string; feature: string }) {
  return (
    <div>
      <PageHeader title={title} />
      <EmptyState
        title={`Abre un proceso para ver ${feature}`}
        hint="Ve a “Procesos”, abre uno y usa sus pestañas."
      />
      <div className="mt-4">
        <Link to="/procesos" className="text-sm font-medium text-brand-700 hover:underline">
          Ir a Procesos →
        </Link>
      </div>
    </div>
  );
}

export default function App() {
  return (
    <Routes>
      <Route element={<Shell />}>
        <Route index element={<DashboardPage />} />
        <Route path="procesos" element={<ProcessListPage />} />
        <Route path="procesos/:id" element={<ProcessDetailPage />} />
        <Route path="levantamiento" element={<IntakePage />} />
        <Route path="flujogramas" element={<FeatureHint title="Flujogramas" feature="el flujograma" />} />
        <Route path="analisis" element={<FeatureHint title="Análisis y mejoras" feature="el análisis" />} />
        <Route
          path="conocimiento"
          element={<PlaceholderPage title="Base de conocimiento" phase="Fase 5" />}
        />
        <Route path="indicadores" element={<PlaceholderPage title="Indicadores" phase="Fase 5" />} />
        <Route path="historial" element={<PlaceholderPage title="Historial" phase="Fase 5" />} />
        <Route
          path="configuracion"
          element={<PlaceholderPage title="Configuración" phase="Fase 6" />}
        />
      </Route>
    </Routes>
  );
}
