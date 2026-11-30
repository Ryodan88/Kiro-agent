// Asistente de IA: describe un proceso en lenguaje natural y la IA lo crea
// (en estado "pendiente de validación") estructurando actividades, decisiones
// y problemas. Integrado con el resto de la app.
import { useToast } from "@/components/common/Toast";
import { Button, Card, EmptyState, Spinner, Textarea } from "@/components/common/ui";
import { PageHeader } from "@/components/layout/Shell";
import { errorMessage } from "@/lib/api";
import { useAiStatus, useCreateProcessFromText } from "@/features/ai/hooks";
import { Sparkles } from "lucide-react";
import { useState } from "react";
import { Link } from "react-router-dom";

const EJEMPLO =
  "El proceso de solicitud de vacaciones empieza cuando el colaborador completa " +
  "un formulario con las fechas. Luego la jefatura revisa la solicitud: si cumple " +
  "los requisitos la aprueba, y si no, la devuelve con observaciones. Cuando se " +
  "aprueba, Recursos Humanos registra las vacaciones en el sistema. A veces las " +
  "aprobaciones se demoran porque la jefatura no está disponible.";

export function AiAssistantPage() {
  const { notify } = useToast();
  const { data: status, isLoading } = useAiStatus();
  const create = useCreateProcessFromText();
  const [text, setText] = useState("");
  const [created, setCreated] = useState<{ id: number; code: string; name: string } | null>(null);

  async function handleCreate() {
    if (!text.trim()) {
      notify("error", "Describe el proceso para que la IA pueda crearlo.");
      return;
    }
    setCreated(null);
    try {
      const proc = await create.mutateAsync(text.trim());
      setCreated({ id: proc.id, code: proc.code, name: proc.name });
      notify("success", `Proceso ${proc.code} creado como pendiente de validación.`);
    } catch (e) {
      notify("error", errorMessage(e));
    }
  }

  return (
    <div>
      <PageHeader
        title="Asistente de IA"
        description="Describe un proceso con tus palabras y la IA lo estructura y lo crea para que lo revises."
      />

      {isLoading ? (
        <Spinner />
      ) : !status?.enabled ? (
        <EmptyState
          title="El asistente de IA no está configurado"
          hint="Agrega tu clave GEMINI_API_KEY en el archivo .env del backend y reinícialo para habilitarlo."
        />
      ) : (
        <div className="flex flex-col gap-4">
          <Card>
            <div className="mb-2 flex items-center gap-2 text-sm text-slate-500">
              <Sparkles className="h-4 w-4 text-brand-600" />
              <span>Modelo: {status.model}</span>
            </div>
            <Textarea
              value={text}
              onChange={(e) => setText(e.target.value)}
              placeholder="Describe aquí el proceso con tus palabras…"
              className="min-h-[180px] w-full"
            />
            <div className="mt-3 flex flex-wrap items-center justify-between gap-2">
              <button
                type="button"
                onClick={() => setText(EJEMPLO)}
                className="text-sm font-medium text-brand-700 hover:underline"
              >
                Usar un ejemplo
              </button>
              <Button onClick={handleCreate} disabled={create.isPending}>
                <Sparkles className="h-4 w-4" />
                {create.isPending ? "Creando proceso…" : "Crear proceso con IA"}
              </Button>
            </div>
            <p className="mt-3 text-xs text-slate-500">
              El proceso se guarda en estado <strong>pendiente de validación</strong> para que lo
              revises y ajustes. La IA no inventa datos que no menciones; lo que falte quedará vacío.
              Esta función usa internet y envía tu texto a Google (Gemini).
            </p>
          </Card>

          {created && (
            <Card>
              <h3 className="font-medium text-slate-800">¡Proceso creado!</h3>
              <p className="mt-1 text-sm text-slate-600">
                Se creó <span className="font-mono">{created.code}</span> — {created.name}. Revísalo,
                ajusta lo que necesites y genera su flujograma desde las actividades.
              </p>
              <div className="mt-3 flex gap-2">
                <Link to={`/procesos/${created.id}`}>
                  <Button>Abrir el proceso</Button>
                </Link>
                <Link to="/procesos">
                  <Button variant="secondary">Ver todos los procesos</Button>
                </Link>
              </div>
            </Card>
          )}
        </div>
      )}
    </div>
  );
}
