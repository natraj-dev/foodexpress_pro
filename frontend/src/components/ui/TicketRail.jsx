const STAGES = [
  { key: "PLACED", label: "Ticket In" },
  { key: "ACCEPTED", label: "Fired" },
  { key: "COOKING", label: "On the Line" },
  { key: "READY_FOR_PICKUP", label: "Plated" },
  { key: "OUT_FOR_DELIVERY", label: "On the Road" },
  { key: "DELIVERED", label: "Delivered" },
];


export default function TicketRail({ status, compact = false }) {
  if (status === "CANCELLED" || status === "REJECTED") {
    return (
      <div className="flex items-center gap-2 py-2">
        <span className="w-2.5 h-2.5 rounded-full bg-maroon" />
        <span className="text-sm font-semibold text-maroon font-body">Order cancelled</span>
      </div>
    );
  }

  const currentIndex = STAGES.findIndex((s) => s.key === status);

  return (
    <div className={`flex items-start ${compact ? "gap-0" : "gap-0"} w-full`} role="list" aria-label="Order progress">
      {STAGES.map((stage, idx) => {
        const done = idx < currentIndex;
        const active = idx === currentIndex;
        const future = idx > currentIndex;
        return (
          <div key={stage.key} className="flex-1 flex flex-col items-center relative" role="listitem">
            <div className="flex items-center w-full">
              <div className={`h-0.5 flex-1 ${idx === 0 ? "opacity-0" : done || active ? "bg-ember" : "bg-paper-dim"}`} />
              <div
                className={`rounded-full flex items-center justify-center shrink-0 font-mono ${compact ? "w-2.5 h-2.5" : "w-7 h-7 text-[10px] font-bold"
                  } ${done
                    ? "bg-ember text-white"
                    : active
                      ? "bg-ember text-white ring-4 ring-ember-light"
                      : "bg-paper-dim text-slate-faint"
                  }`}
              >
                {!compact && (done ? "✓" : idx + 1)}
              </div>
              <div className={`h-0.5 flex-1 ${idx === STAGES.length - 1 ? "opacity-0" : done ? "bg-ember" : "bg-paper-dim"}`} />
            </div>
            {!compact && (
              <span className={`mt-2 text-[11px] font-semibold text-center font-body ${active ? "text-ember" : future ? "text-slate-faint" : "text-ink"}`}>
                {stage.label}
              </span>
            )}
          </div>
        );
      })}
    </div>
  );
}

export function TicketCard({ children, className = "", tilt = false, notchClass = "notch-flour" }) {
  const rotation = tilt ? (Math.random() > 0.5 ? "1deg" : "-1deg") : "0deg";
  return (
    <div
      className={`ticket ${notchClass} shadow-card animate-ticket-in ${className}`}
      style={{ "--tilt": rotation }}
    >
      {children}
    </div>
  );
}
