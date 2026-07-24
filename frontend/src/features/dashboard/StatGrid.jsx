import { Card } from "../../components/ui/Card";
import { Badge } from "../../components/ui/Badge";

export function StatGrid({ stats }) {
  return (
    <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
      {stats.map((stat) => (
        <Card key={stat.label}>
          <div className="flex items-start justify-between">
            <div>
              <p className="text-sm text-muted">{stat.label}</p>
              <p className="mt-2 text-3xl font-semibold">{stat.value}</p>
            </div>
            {stat.hint ? <Badge>{stat.hint}</Badge> : null}
          </div>
        </Card>
      ))}
    </div>
  );
}
