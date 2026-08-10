export default function Textarea({ label, error, className = "", id, rows = 3, ...rest }) {
  const inputId = id || rest.name;
  return (
    <label className="block" htmlFor={inputId}>
      {label && <span className="block text-sm font-semibold text-ink mb-1.5">{label}</span>}
      <textarea
        id={inputId}
        rows={rows}
        className={`w-full rounded-xl border px-3.5 py-2.5 text-sm font-body bg-white text-slate-ink placeholder:text-slate-faint outline-none resize-none ${
          error ? "border-maroon" : "border-paper-dim focus:border-ember"
        } ${className}`}
        {...rest}
      />
      {error && <span className="block text-xs text-maroon mt-1">{error}</span>}
    </label>
  );
}
