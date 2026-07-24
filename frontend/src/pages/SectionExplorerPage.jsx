import { Link, useParams } from "react-router-dom";
import { Button } from "../components/ui/Button";
import { Card } from "../components/ui/Card";
import { PageHeader } from "../components/ui/PageHeader";
import { SectionTreePanel } from "../features/section/SectionTreePanel";

export function SectionExplorerPage() {
  const { worldId, bookId } = useParams();

  return (
    <div className="space-y-6">
      <PageHeader
        title="Section Explorer"
        description="Navigate hierarchy: main sections, subsections, and entry organization."
        actions={
          <Link to={`/worlds/${worldId}/books/${bookId}`}>
            <Button variant="ghost">Back to Book</Button>
          </Link>
        }
      />

      <div className="grid gap-6 xl:grid-cols-[2fr_1fr]">
        <SectionTreePanel bookId={bookId} />
        <Card>
          <h3 className="text-lg font-semibold">Explorer Notes</h3>
          <p className="mt-2 text-sm text-muted">
            Reordering runs against backend order fields. Use drag-and-drop for fast movement, and
            use arrows as the stable fallback.
          </p>
        </Card>
      </div>
    </div>
  );
}
