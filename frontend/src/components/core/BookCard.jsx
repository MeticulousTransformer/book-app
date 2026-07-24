import { Link } from "react-router-dom";
import { Card } from "../ui/Card";
import { clsx } from "../../lib/utils/clsx";

function Detail({ label, value }) {
  return (
    <div className="rounded-md border border-border bg-surface px-2 py-1.5">
      <p className="text-[11px] uppercase tracking-[0.12em] text-muted">{label}</p>
      <p className="text-sm font-semibold">{value}</p>
    </div>
  );
}

export function BookCard({
  book,
  details = {},
  to,
  onOpen,
  className,
}) {
  const content = (
    <Card className={clsx("space-y-4 transition hover:border-accent", className)}>
      <div>
        <h3 className="text-lg font-semibold">{book?.title || "Untitled Book"}</h3>
        <p className="mt-1 line-clamp-2 text-sm text-muted">{book?.summary || "No summary yet."}</p>
      </div>
      <div className="grid grid-cols-3 gap-2">
        <Detail label="Main" value={details.mainSections ?? 0} />
        <Detail label="Subs" value={details.subsections ?? 0} />
        <Detail label="Entries" value={details.entries ?? 0} />
      </div>
    </Card>
  );

  if (to) {
    return <Link to={to}>{content}</Link>;
  }

  if (onOpen) {
    return (
      <button type="button" onClick={() => onOpen(book)} className="w-full text-left">
        {content}
      </button>
    );
  }

  return content;
}
