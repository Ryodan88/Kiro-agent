// Configuración: respaldo y restauración de la base de datos.
import { useToast } from "@/components/common/Toast";
import { Button, Card, EmptyState, Spinner } from "@/components/common/ui";
import { PageHeader } from "@/components/layout/Shell";
import {
  hasCustomBackground,
  readImageAsDataUrl,
  resetBackground,
  setCustomBackground,
} from "@/lib/background";
import { api, errorMessage } from "@/lib/api";
import { formatDate } from "@/lib/labels";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { DatabaseBackup, ImageIcon, RotateCcw } from "lucide-react";
import { useRef, useState } from "react";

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

      <AppearanceCard />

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


/** Tarjeta para personalizar el fondo de pantalla de la aplicación. */
function AppearanceCard() {
  const { notify } = useToast();
  const inputRef = useRef<HTMLInputElement>(null);
  const [custom, setCustom] = useState(hasCustomBackground());

  async function handleFile(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (!file) return;
    if (!file.type.startsWith("image/")) {
      notify("error", "Selecciona un archivo de imagen.");
      return;
    }
    // Límite prudente para no saturar el almacenamiento del navegador.
    if (file.size > 4 * 1024 * 1024) {
      notify("error", "La imagen supera los 4 MB. Usa una más liviana.");
      return;
    }
    try {
      const dataUrl = await readImageAsDataUrl(file);
      setCustomBackground(dataUrl);
      setCustom(true);
      notify("success", "Fondo actualizado.");
    } catch (err) {
      notify("error", err instanceof Error ? err.message : "No se pudo cargar la imagen.");
    } finally {
      if (inputRef.current) inputRef.current.value = "";
    }
  }

  function handleReset() {
    resetBackground();
    setCustom(false);
    notify("success", "Se restauró el fondo por defecto.");
  }

  return (
    <Card className="mb-4">
      <h2 className="mb-1 font-medium text-slate-800">Apariencia</h2>
      <p className="mb-3 text-sm text-slate-500">
        Personaliza el fondo de pantalla de la aplicación. La imagen se guarda en este equipo.
      </p>
      <div className="flex flex-wrap items-center gap-2">
        <input
          ref={inputRef}
          type="file"
          accept="image/*"
          onChange={handleFile}
          className="hidden"
        />
        <Button onClick={() => inputRef.current?.click()}>
          <ImageIcon className="h-4 w-4" /> Subir fondo
        </Button>
        {custom && (
          <Button variant="secondary" onClick={handleReset}>
            <RotateCcw className="h-4 w-4" /> Volver al fondo por defecto
          </Button>
        )}
      </div>
    </Card>
  );
}
