export default function Select({ label, error, className = "", id, children, ...rest }) {
  const inputId = id || rest.name;
  return (
    <label className="block" htmlFor={inputId}>
      {label && <span className="block text-sm font-semibold text-ink mb-1.5">{label}</span>}
      <select
        id={inputId}
        className={`w-full rounded-xl border px-3.5 py-2.5 text-sm font-body bg-white text-slate-ink outline-none ${
          error ? "border-maroon" : "border-paper-dim focus:border-ember"
        } ${className}`}
        {...rest}
      >
        {children}
      </select>
      {error && <span className="block text-xs text-maroon mt-1">{error}</span>}
    </label>
  );
}
