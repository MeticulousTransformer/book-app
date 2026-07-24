export function Badge({ children }) {
  return (
    <span className="inline-flex items-center rounded-full border border-border bg-surface px-2 py-1 text-xs text-muted">
      {children}
    </span>
  );
}
