// Pagina temporal para secciones que se implementan en fases posteriores.
import { EmptyState } from "@/components/common/ui";
import { PageHeader } from "@/components/layout/Shell";

export function PlaceholderPage({
  title,
  phase,
}: {
  title: string;
  phase: string;
}) {
  return (
    <div>
      <PageHeader title={title} />
      <EmptyState
        title="Disponible próximamente"
        hint={`Esta sección se implementa en la ${phase}.`}
      />
    </div>
  );
}
