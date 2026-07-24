export function LoadingState({
  label = "Loading...",
  className = "",
}) {
  return (
    <div className={`inline-flex items-center gap-2 text-sm text-muted ${className}`}>
      <span className="h-3.5 w-3.5 animate-spin rounded-full border-2 border-muted/40 border-t-accent" />
      <span>{label}</span>
    </div>
  );
}
