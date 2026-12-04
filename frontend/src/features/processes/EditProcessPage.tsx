// Formulario para editar un proceso ya guardado.
// Carga los datos actuales y guarda los cambios con PUT /api/processes/{id}.
import { Button, Card, EmptyState, Field, Input, Select, Spinner, Textarea } from "@/components/common/ui";
import { useToast } from "@/components/common/Toast";
import { PageHeader } from "@/components/layout/Shell";
import { errorMessage } from "@/lib/api";
import { useAreas, useProcess, useUpdateProcess } from "@/features/processes/hooks";
import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";

interface FormState {
  name: string;
  area_id: string;
  category: string;
  description: string;
  objective: string;
  main_responsible: string;
  frequency: string;
  trigger_event: string;
  prerequisites: string;
  required_inputs: string;
  systems: string;
  expected_result: string;
  target_user_area: string;
  observations: string;
}

const EMPTY: FormState = {
  name: "",
  area_id: "",
  category: "",
  description: "",
  objective: "",
  main_responsible: "",
  frequency: "",
  trigger_event: "",
  prerequisites: "",
  required_inputs: "",
  systems: "",
  expected_result: "",
  target_user_area: "",
  observations: "",
};

// Convierte un valor del proceso (puede ser null) en texto para el formulario.
const asText = (v: unknown) => (v === null || v === undefined ? "" : String(v));

export function EditProcessPage() {
  const { id } = useParams();
  const processId = Number(id);
  const navigate = useNavigate();
  const { notify } = useToast();
  const { data: areas } = useAreas();
  const { data: process, isLoading } = useProcess(processId);
  const update = useUpdateProcess(processId);
  const [form, setForm] = useState<FormState>(EMPTY);

  // Cuando llegan los datos del proceso, rellena el formulario.
  useEffect(() => {
    if (!process) return;
    setForm({
      name: asText(process.name),
      area_id: process.area_id ? String(process.area_id) : "",
      category: asText(process.category),
      description: asText(process.description),
      objective: asText(process.objective),
      main_responsible: asText(process.main_responsible),
      frequency: asText(process.frequency),
      trigger_event: asText(process.trigger_event),
      prerequisites: asText(process.prerequisites),
      required_inputs: asText(process.required_inputs),
      systems: asText(process.systems),
      expected_result: asText(process.expected_result),
      target_user_area: asText(process.target_user_area),
      observations: asText(process.observations),
    });
  }, [process]);

  const set = (field: keyof FormState) => (e: { target: { value: string } }) =>
    setForm((f) => ({ ...f, [field]: e.target.value }));

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!form.name.trim()) {
      notify("error", "El nombre del proceso es obligatorio.");
      return;
    }
    // Normaliza: cadenas vacías -> null; area_id -> número o null.
    const payload: Record<string, unknown> = { name: form.name.trim() };
    for (const [key, value] of Object.entries(form)) {
      if (key === "name") continue;
      if (key === "area_id") {
        payload.area_id = value ? Number(value) : null;
      } else {
        payload[key] = value.trim() === "" ? null : value;
      }
    }
    try {
      await update.mutateAsync(payload);
      notify("success", "Proceso actualizado.");
      navigate(`/procesos/${processId}`);
    } catch (err) {
      notify("error", errorMessage(err));
    }
  }

  if (isLoading) return <Spinner />;
  if (!process)
    return <EmptyState title="Proceso no encontrado" hint="Puede que haya sido eliminado." />;

  return (
    <form onSubmit={handleSubmit}>
      <PageHeader
        title="Editar proceso"
        description={`${process.code} · modifica los datos y guarda los cambios.`}
        actions={
          <>
            <Button type="button" variant="secondary" onClick={() => navigate(`/procesos/${processId}`)}>
              Cancelar
            </Button>
            <Button type="submit" disabled={update.isPending}>
              {update.isPending ? "Guardando…" : "Guardar cambios"}
            </Button>
          </>
        }
      />

      <div className="flex flex-col gap-4">
        <Card>
          <h2 className="mb-4 font-medium text-slate-800">Identificación</h2>
          <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
            <Field label="Nombre del proceso *">
              <Input value={form.name} onChange={set("name")} placeholder="Ej. Solicitud de vacaciones" />
            </Field>
            <Field label="Área responsable">
              <Select value={form.area_id} onChange={set("area_id")}>
                <option value="">Sin área</option>
                {areas?.map((a) => (
                  <option key={a.id} value={a.id}>
                    {a.name}
                  </option>
                ))}
              </Select>
            </Field>
            <Field label="Categoría">
              <Input value={form.category} onChange={set("category")} />
            </Field>
            <Field label="Responsable principal">
              <Input value={form.main_responsible} onChange={set("main_responsible")} />
            </Field>
            <Field label="Frecuencia">
              <Input value={form.frequency} onChange={set("frequency")} placeholder="Ej. Mensual" />
            </Field>
          </div>
          <div className="mt-4 grid grid-cols-1 gap-4">
            <Field label="Descripción general">
              <Textarea value={form.description} onChange={set("description")} />
            </Field>
            <Field label="Objetivo">
              <Textarea value={form.objective} onChange={set("objective")} />
            </Field>
          </div>
        </Card>

        <Card>
          <h2 className="mb-4 font-medium text-slate-800">Contexto del proceso</h2>
          <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
            <Field label="Evento que inicia el proceso">
              <Textarea value={form.trigger_event} onChange={set("trigger_event")} />
            </Field>
            <Field label="Requisitos previos">
              <Textarea value={form.prerequisites} onChange={set("prerequisites")} />
            </Field>
            <Field label="Entradas necesarias">
              <Textarea value={form.required_inputs} onChange={set("required_inputs")} />
            </Field>
            <Field label="Sistemas o plataformas">
              <Textarea value={form.systems} onChange={set("systems")} />
            </Field>
            <Field label="Resultado esperado">
              <Textarea value={form.expected_result} onChange={set("expected_result")} />
            </Field>
            <Field label="Usuario o área destinataria">
              <Input value={form.target_user_area} onChange={set("target_user_area")} />
            </Field>
          </div>
          <div className="mt-4">
            <Field label="Observaciones">
              <Textarea value={form.observations} onChange={set("observations")} />
            </Field>
          </div>
        </Card>
      </div>
    </form>
  );
}
