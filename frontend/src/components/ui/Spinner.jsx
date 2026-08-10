export default function Spinner({ className = "h-6 w-6", label = "Loading" }) {
  return (
    <div className="flex items-center justify-center py-8" role="status" aria-label={label}>
      <svg className={`animate-spin text-ember ${className}`} viewBox="0 0 24 24" fill="none">
        <circle className="opacity-20" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
        <path className="opacity-90" fill="currentColor" d="M4 12a8 8 0 018-8v4a4 4 0 00-4 4H4z" />
      </svg>
    </div>
  );
}
