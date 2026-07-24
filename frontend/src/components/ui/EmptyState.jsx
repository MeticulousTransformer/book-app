export function EmptyState({
  title,
  message,
  action,
  className = "",
}) {
  return (
    <div className={`rounded-xl border border-dashed border-border bg-surface px-6 py-10 text-center ${className}`}>
      <h3 className="text-lg font-medium">{title}</h3>
      <p className="mt-2 text-sm text-muted">{message}</p>
      {action ? <div className="mt-4">{action}</div> : null}
    </div>
  );
}
