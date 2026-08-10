export default function StatCard({ label, value, sublabel, tone = "ink", icon }) {
  const tones = {
    ink: "text-ink",
    ember: "text-ember",
    basil: "text-basil",
    saffron: "text-saffron",
  };
  return (
    <div className="bg-white rounded-xl2 border border-paper-dim shadow-card p-5">
      <div className="flex items-center justify-between mb-2">
        <span className="text-xs font-semibold uppercase tracking-wide text-slate-muted">{label}</span>
        {icon && <span className="text-lg opacity-70">{icon}</span>}
      </div>
      <div className={`font-display text-3xl ${tones[tone]}`}>{value}</div>
      {sublabel && <div className="text-xs text-slate-faint mt-1">{sublabel}</div>}
    </div>
  );
}
