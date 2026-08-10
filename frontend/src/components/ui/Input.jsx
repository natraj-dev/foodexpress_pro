export default function Input({ label, error, hint, className = "", id, required, ...rest }) {
  const inputId = id || rest.name;
  return (
    <label className="block" htmlFor={inputId}>
      {label && (
        <span className="block text-sm font-semibold text-ink mb-1.5">
          {label} {required && <span className="text-ember">*</span>}
        </span>
      )}
      <input
        id={inputId}
        required={required}
        className={`w-full rounded-xl border px-3.5 py-2.5 text-sm font-body bg-white text-slate-ink placeholder:text-slate-faint transition-colors ${
          error ? "border-maroon" : "border-paper-dim focus:border-ember"
        } outline-none ${className}`}
        {...rest}
      />
      {hint && !error && <span className="block text-xs text-slate-muted mt-1">{hint}</span>}
      {error && <span className="block text-xs text-maroon mt-1">{error}</span>}
    </label>
  );
}
