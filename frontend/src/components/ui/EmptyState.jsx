export default function EmptyState({ icon, title, description, action }) {
  return (
    <div className="text-center py-14 px-6">
      {icon && <div className="text-4xl mb-3">{icon}</div>}
      <h3 className="font-display text-xl text-ink mb-1">{title}</h3>
      {description && <p className="text-sm text-slate-muted max-w-sm mx-auto">{description}</p>}
      {action && <div className="mt-5">{action}</div>}
    </div>
  );
}
