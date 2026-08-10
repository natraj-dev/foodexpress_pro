export default function Button({
  children,
  variant = "primary",
  size = "md",
  className = "",
  disabled = false,
  loading = false,
  type = "button",
  ...rest
}) {
  const base = "inline-flex items-center justify-center gap-2 font-body font-semibold rounded-full transition-all duration-150 disabled:opacity-50 disabled:cursor-not-allowed";
  const sizes = {
    sm: "px-3.5 py-1.5 text-sm",
    md: "px-5 py-2.5 text-sm",
    lg: "px-7 py-3.5 text-base",
  };
  const variants = {
    primary: "bg-ember text-white hover:bg-ember-deep shadow-card active:scale-[0.98]",
    dark: "bg-ink text-flour hover:bg-ink-soft active:scale-[0.98]",
    outline: "border-2 border-ink text-ink hover:bg-ink hover:text-flour active:scale-[0.98]",
    ghost: "text-ink hover:bg-paper",
    subtle: "bg-paper text-ink hover:bg-paper-dim",
    danger: "bg-maroon text-white hover:bg-maroon/90",
    success: "bg-basil text-white hover:bg-basil/90",
  };
  return (
    <button
      type={type}
      disabled={disabled || loading}
      className={`${base} ${sizes[size]} ${variants[variant]} ${className}`}
      {...rest}
    >
      {loading && (
        <svg className="animate-spin h-4 w-4" viewBox="0 0 24 24" fill="none">
          <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
          <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v4a4 4 0 00-4 4H4z" />
        </svg>
      )}
      {children}
    </button>
  );
}
