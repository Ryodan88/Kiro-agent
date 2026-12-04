// Definición de rutas de la aplicación.
import { Shell } from "@/components/layout/Shell";
import { AiAssistantPage } from "@/features/ai/AiAssistantPage";
import { DashboardPage } from "@/features/dashboard/DashboardPage";
import { IntakePage } from "@/features/intake/IntakePage";
import { KnowledgePage } from "@/features/knowledge/KnowledgePage";
import { MetricsPage } from "@/features/metrics/MetricsPage";
import { MyDayPage } from "@/features/tasks/MyDayPage";
import { SettingsPage } from "@/features/settings/SettingsPage";
import { EditProcessPage } from "@/features/processes/EditProcessPage";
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
        <Route path="mi-dia" element={<MyDayPage />} />
        <Route path="asistente" element={<AiAssistantPage />} />
        <Route path="procesos" element={<ProcessListPage />} />
        <Route path="procesos/:id" element={<ProcessDetailPage />} />
        <Route path="procesos/:id/editar" element={<EditProcessPage />} />
        <Route path="levantamiento" element={<IntakePage />} />
        <Route path="flujogramas" element={<FeatureHint title="Flujogramas" feature="el flujograma" />} />
        <Route path="analisis" element={<FeatureHint title="Análisis y mejoras" feature="el análisis" />} />
        <Route path="conocimiento" element={<KnowledgePage />} />
        <Route path="indicadores" element={<MetricsPage />} />
        <Route
          path="historial"
          element={<FeatureHint title="Historial" feature="el historial de versiones" />}
        />
        <Route path="configuracion" element={<SettingsPage />} />
      </Route>
    </Routes>
  );
}
