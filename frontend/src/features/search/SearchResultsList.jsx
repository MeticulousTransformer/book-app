import { Link } from "react-router-dom";
import { Badge } from "../../components/ui/Badge";
import { Card } from "../../components/ui/Card";
import { getSearchResultHref } from "./searchConfig";

function ResultCard({ item }) {
  const href = getSearchResultHref(item);
  const content = (
    <Card className={href ? "transition hover:border-accent" : ""}>
      <div className="flex items-start justify-between gap-3">
        <div className="space-y-1">
          <p className="font-medium">{item.label}</p>
          {item.snippet ? <p className="text-sm text-muted">{item.snippet}</p> : null}
          {item.world_id ? <p className="text-xs text-muted">World #{item.world_id}</p> : null}
        </div>
        <Badge>{item.type}</Badge>
      </div>
    </Card>
  );

  if (!href) {
    return content;
  }
  return <Link to={href}>{content}</Link>;
}

export function SearchResultsList({ items, total = 0 }) {
  if (!items.length) {
    return (
      <Card>
        <p className="text-sm text-muted">No results yet. Try searching by title, name, or content.</p>
      </Card>
    );
  }

  return (
    <div className="space-y-3">
      <p className="text-sm text-muted">{total || items.length} result(s)</p>
      {items.map((item) => (
        <ResultCard key={`${item.type}-${item.id}`} item={item} />
      ))}
    </div>
  );
}
