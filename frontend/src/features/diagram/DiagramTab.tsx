// Pestaña de flujograma: editor visual con React Flow.
// Permite generar el diagrama desde las actividades, agregar/editar/mover nodos,
// conectar actividades y guardar los cambios (posiciones y conexiones).
import { useToast } from "@/components/common/Toast";
import { Button, Spinner } from "@/components/common/ui";
import { errorMessage } from "@/lib/api";
import { NODE_TYPE_LABELS } from "@/lib/labels";
import { useDiagram, useDiagramMutations } from "@/features/processes/featureHooks";
import type { DiagramNodeType } from "@/types";
import {
  addEdge,
  Background,
  type Connection,
  Controls,
  type Edge,
  type Node,
  ReactFlow,
  ReactFlowProvider,
  useEdgesState,
  useNodesState,
} from "@xyflow/react";
import "@xyflow/react/dist/style.css";
import { Plus, RefreshCw, Save } from "lucide-react";
import { useCallback, useEffect, useState } from "react";

// Color de fondo de cada tipo de nodo.
const NODE_COLORS: Record<DiagramNodeType, string> = {
  inicio: "#dcfce7",
  fin: "#fee2e2",
  actividad: "#e0e7ff",
  decision: "#fef9c3",
  documento: "#e0f2fe",
  sistema_externo: "#f3e8ff",
};

function styledNode(key: string, type: DiagramNodeType, label: string, x: number, y: number): Node {
  return {
    id: key,
    position: { x, y },
    data: { label: label || NODE_TYPE_LABELS[type] },
    style: {
      background: NODE_COLORS[type],
      border: "1px solid #cbd5e1",
      borderRadius: type === "decision" ? 4 : 8,
      padding: 8,
      fontSize: 12,
      width: 160,
      textAlign: "center" as const,
    },
  };
}

function InnerDiagram({ processId }: { processId: number }) {
  const { notify } = useToast();
  const { data, isLoading } = useDiagram(processId);
  const { save, generate } = useDiagramMutations(processId);

  const [nodes, setNodes, onNodesChange] = useNodesState<Node>([]);
  const [edges, setEdges, onEdgesChange] = useEdgesState<Edge>([]);
  // Guarda el tipo de cada nodo por su id, para reconstruir al guardar.
  const [nodeTypes, setNodeTypes] = useState<Record<string, DiagramNodeType>>({});
  const [newType, setNewType] = useState<DiagramNodeType>("actividad");

  // Carga el diagrama desde la API al componente.
  useEffect(() => {
    if (!data) return;
    setNodes(
      data.nodes.map((n) => styledNode(n.node_key, n.type, n.label ?? "", n.pos_x, n.pos_y)),
    );
    setEdges(
      data.edges.map((e, i) => ({
        id: `e-${i}`,
        source: e.source_key,
        target: e.target_key,
        label: e.label ?? undefined,
      })),
    );
    setNodeTypes(Object.fromEntries(data.nodes.map((n) => [n.node_key, n.type])));
  }, [data, setNodes, setEdges]);

  const onConnect = useCallback(
    (conn: Connection) => setEdges((eds) => addEdge({ ...conn, id: `e-${Date.now()}` }, eds)),
    [setEdges],
  );

  function addNode() {
    const key = `node-${Date.now()}`;
    const label = window.prompt(`Etiqueta del nodo (${NODE_TYPE_LABELS[newType]})`, "");
    if (label === null) return;
    setNodes((nds) => [...nds, styledNode(key, newType, label, 120, 60 + nds.length * 20)]);
    setNodeTypes((t) => ({ ...t, [key]: newType }));
  }

  async function handleGenerate() {
    if (!window.confirm("Generar el flujograma desde las actividades reemplazará el diagrama actual. ¿Continuar?"))
      return;
    try {
      await generate.mutateAsync();
      notify("success", "Flujograma generado desde las actividades.");
    } catch (err) {
      notify("error", errorMessage(err));
    }
  }

  async function handleSave() {
    try {
      await save.mutateAsync({
        layout_meta: null,
        nodes: nodes.map((n) => ({
          node_key: n.id,
          type: nodeTypes[n.id] ?? "actividad",
          label: typeof n.data.label === "string" ? n.data.label : "",
          pos_x: n.position.x,
          pos_y: n.position.y,
          activity_id: null,
          decision_id: null,
        })),
        edges: edges.map((e) => ({
          source_key: e.source,
          target_key: e.target,
          label: typeof e.label === "string" ? e.label : null,
        })),
      });
      notify("success", "Flujograma guardado.");
    } catch (err) {
      notify("error", errorMessage(err));
    }
  }

  if (isLoading) return <Spinner />;

  return (
    <div className="flex flex-col gap-3">
      <div className="flex flex-wrap items-center gap-2">
        <Button variant="secondary" onClick={handleGenerate} disabled={generate.isPending}>
          <RefreshCw className="h-4 w-4" /> Generar desde actividades
        </Button>
        <div className="flex items-center gap-1">
          <select
            value={newType}
            onChange={(e) => setNewType(e.target.value as DiagramNodeType)}
            className="rounded-lg border border-slate-300 px-2 py-2 text-sm"
          >
            {(Object.keys(NODE_TYPE_LABELS) as DiagramNodeType[]).map((t) => (
              <option key={t} value={t}>
                {NODE_TYPE_LABELS[t]}
              </option>
            ))}
          </select>
          <Button variant="secondary" onClick={addNode}>
            <Plus className="h-4 w-4" /> Agregar nodo
          </Button>
        </div>
        <Button onClick={handleSave} disabled={save.isPending} className="ml-auto">
          <Save className="h-4 w-4" /> {save.isPending ? "Guardando…" : "Guardar flujograma"}
        </Button>
      </div>

      <div className="h-[520px] overflow-hidden rounded-2xl border border-white/70 bg-white shadow-glass">
        <ReactFlow
          nodes={nodes}
          edges={edges}
          onNodesChange={onNodesChange}
          onEdgesChange={onEdgesChange}
          onConnect={onConnect}
          fitView
        >
          <Background />
          <Controls />
        </ReactFlow>
      </div>
      <p className="text-xs text-slate-500">
        Arrastra los nodos para moverlos. Conéctalos arrastrando desde el borde de uno a otro. No
        olvides <strong>Guardar flujograma</strong> para conservar los cambios.
      </p>
    </div>
  );
}

export function DiagramTab({ processId }: { processId: number }) {
  return (
    <ReactFlowProvider>
      <InnerDiagram processId={processId} />
    </ReactFlowProvider>
  );
}
