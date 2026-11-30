// Insignia visual del estado de un proceso.
import { STATUS_LABELS, STATUS_STYLES } from "@/lib/labels";
import type { ProcessStatus } from "@/types";

export function StatusBadge({ status }: { status: ProcessStatus }) {
  return (
    <span
      className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium ${STATUS_STYLES[status]}`}
    >
      {STATUS_LABELS[status]}
    </span>
  );
}
