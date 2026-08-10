const TONES = {
  ember: "bg-ember-light text-ember-deep",
  basil: "bg-basil-light text-basil",
  saffron: "bg-saffron-light text-saffron",
  maroon: "bg-maroon-light text-maroon",
  ink: "bg-ink text-flour",
  neutral: "bg-paper text-slate-muted",
};

export default function Badge({ children, tone = "neutral", className = "" }) {
  return (
    <span className={`inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-xs font-semibold font-body ${TONES[tone]} ${className}`}>
      {children}
    </span>
  );
}
