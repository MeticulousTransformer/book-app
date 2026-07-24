import { Link } from "react-router-dom";
import { Card } from "../ui/Card";
import { clsx } from "../../lib/utils/clsx";

function StatItem({ label, value }) {
  return (
    <div className="rounded-md border border-border bg-surface px-2 py-1.5">
      <p className="text-[11px] uppercase tracking-[0.12em] text-muted">{label}</p>
      <p className="text-sm font-semibold text-text">{value}</p>
    </div>
  );
}

export function WorldCard({
  world,
  stats = {},
  to,
  onOpen,
  className,
}) {
  const content = (
    <Card className={clsx("space-y-4 transition hover:border-accent", className)}>
      <div>
        <h3 className="text-lg font-semibold">{world?.name || "Untitled World"}</h3>
        <p className="mt-1 line-clamp-2 text-sm text-muted">
          {world?.description || "No description yet."}
        </p>
      </div>
      <div className="grid grid-cols-3 gap-2">
        <StatItem label="Books" value={stats.books ?? 0} />
        <StatItem label="Chars" value={stats.characters ?? 0} />
        <StatItem label="Places" value={stats.places ?? 0} />
      </div>
    </Card>
  );

  if (to) {
    return <Link to={to}>{content}</Link>;
  }

  if (onOpen) {
    return (
      <button type="button" onClick={() => onOpen(world)} className="w-full text-left">
        {content}
      </button>
    );
  }

  return content;
}
