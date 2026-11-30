// Configuración: respaldo y restauración de la base de datos.
import { useToast } from "@/components/common/Toast";
import { Button, Card, EmptyState, Spinner } from "@/components/common/ui";
import { PageHeader } from "@/components/layout/Shell";
import { api, errorMessage } from "@/lib/api";
import { formatDate } from "@/lib/labels";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { DatabaseBackup, RotateCcw } from "lucide-react";

interface Backup {
  filename: string;
  size_bytes: number;
  created_at: string;
}

export function SettingsPage() {
  const { notify } = useToast();
  const qc = useQueryClient();

  const { data, isLoading } = useQuery({
    queryKey: ["backups"],
    queryFn: async () => (await api.get<Backup[]>("/api/backups")).data,
  });

  const create = useMutation({
    mutationFn: async () => (await api.post("/api/backups")).data,
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["backups"] });
      notify("success", "Respaldo creado.");
    },
    onError: (e) => notify("error", errorMessage(e)),
  });

  const restore = useMutation({
    mutationFn: async (filename: string) =>
      (await api.post("/api/backups/restore", { filename })).data,
    onSuccess: () => notify("success", "Base de datos restaurada. Recarga la página para ver los datos."),
    onError: (e) => notify("error", errorMessage(e)),
  });

  function handleRestore(filename: string) {
    if (
      !window.confirm(
        `¿Restaurar la base de datos desde "${filename}"? Se guardará una copia de seguridad de los datos actuales antes de reemplazarlos.`,
      )
    )
      return;
    restore.mutate(filename);
  }

  return (
    <div>
      <PageHeader
        title="Configuración"
        description="Respaldo y restauración de la base de datos local."
        actions={
          <Button onClick={() => create.mutate()} disabled={create.isPending}>
            <DatabaseBackup className="h-4 w-4" /> Crear respaldo
          </Button>
        }
      />

      <Card>
        <h2 className="mb-3 font-medium text-slate-800">Respaldos disponibles</h2>
        {isLoading ? (
          <Spinner />
        ) : !data || data.length === 0 ? (
          <EmptyState
            title="No hay respaldos todavía"
            hint="Crea el primero con “Crear respaldo”."
          />
        ) : (
          <ul className="divide-y divide-slate-100">
            {data.map((b) => (
              <li key={b.filename} className="flex items-center justify-between py-2.5">
                <div>
                  <p className="font-mono text-sm text-slate-700">{b.filename}</p>
                  <p className="text-xs text-slate-400">
                    {formatDate(b.created_at)} · {(b.size_bytes / 1024).toFixed(0)} KB
                  </p>
                </div>
                <Button variant="secondary" onClick={() => handleRestore(b.filename)}>
                  <RotateCcw className="h-4 w-4" /> Restaurar
                </Button>
              </li>
            ))}
          </ul>
        )}
      </Card>

      <p className="mt-4 text-xs text-slate-500">
        Los respaldos se guardan en la carpeta configurada en el backend (variable{" "}
        <code>BACKUP_DIR</code>). Al restaurar, se crea automáticamente una copia de seguridad de
        los datos actuales por si necesitas revertir.
      </p>
    </div>
  );
}
