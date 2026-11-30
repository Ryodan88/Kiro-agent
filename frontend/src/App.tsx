// Definición de rutas de la aplicación.
import { Shell } from "@/components/layout/Shell";
import { PlaceholderPage } from "@/features/common/PlaceholderPage";
import { DashboardPage } from "@/features/dashboard/DashboardPage";
import { IntakePage } from "@/features/intake/IntakePage";
import { ProcessDetailPage } from "@/features/processes/ProcessDetailPage";
import { ProcessListPage } from "@/features/processes/ProcessListPage";
import { Route, Routes } from "react-router-dom";

export default function App() {
  return (
    <Routes>
      <Route element={<Shell />}>
        <Route index element={<DashboardPage />} />
        <Route path="procesos" element={<ProcessListPage />} />
        <Route path="procesos/:id" element={<ProcessDetailPage />} />
        <Route path="levantamiento" element={<IntakePage />} />
        <Route path="flujogramas" element={<PlaceholderPage title="Flujogramas" phase="Fase 4" />} />
        <Route path="analisis" element={<PlaceholderPage title="Análisis y mejoras" phase="Fase 4" />} />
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
