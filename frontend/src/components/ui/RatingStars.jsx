export default function RatingStars({ value = 0, size = "text-sm", showValue = true }) {
  const rounded = Math.round(value * 2) / 2;
  return (
    <span className={`inline-flex items-center gap-1 ${size}`}>
      <span className="text-saffron" aria-hidden="true">
        {"★".repeat(Math.floor(rounded))}
        {rounded % 1 !== 0 ? "⯨" : ""}
        {"☆".repeat(5 - Math.ceil(rounded))}
      </span>
      {showValue && <span className="text-slate-muted font-medium">{value?.toFixed?.(1) ?? "0.0"}</span>}
    </span>
  );
}
