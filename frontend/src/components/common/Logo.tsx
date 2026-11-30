// Logo de ProcessHub: una neurona estilizada (organiza y conecta).
export function Logo({ className = "h-8 w-8" }: { className?: string }) {
  return (
    <svg viewBox="0 0 48 48" className={className} aria-label="ProcessHub" role="img">
      <defs>
        <linearGradient id="neuron-bg" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stopColor="#12b76a" />
          <stop offset="100%" stopColor="#027a48" />
        </linearGradient>
      </defs>
      <rect x="0" y="0" width="48" height="48" rx="12" fill="url(#neuron-bg)" />
      {/* Dendritas (conexiones) */}
      <g stroke="white" strokeWidth="1.6" strokeLinecap="round" opacity="0.95">
        <line x1="24" y1="24" x2="13" y2="13" />
        <line x1="24" y1="24" x2="36" y2="14" />
        <line x1="24" y1="24" x2="12" y2="30" />
        <line x1="24" y1="24" x2="34" y2="34" />
        <line x1="24" y1="24" x2="24" y2="38" />
      </g>
      {/* Nodos (sinapsis) */}
      <g fill="white">
        <circle cx="13" cy="13" r="2.6" />
        <circle cx="36" cy="14" r="2.2" />
        <circle cx="12" cy="30" r="2.2" />
        <circle cx="34" cy="34" r="2.6" />
        <circle cx="24" cy="38" r="2" />
      </g>
      {/* Cuerpo de la neurona */}
      <circle cx="24" cy="24" r="4.6" fill="white" />
      <circle cx="24" cy="24" r="2.2" fill="#027a48" />
    </svg>
  );
}
