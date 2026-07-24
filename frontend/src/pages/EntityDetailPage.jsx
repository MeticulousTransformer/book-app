import { Link, useParams } from "react-router-dom";
import { Button } from "../components/ui/Button";
import { Card } from "../components/ui/Card";
import { EmptyState } from "../components/ui/EmptyState";
import { ErrorState } from "../components/ui/ErrorState";
import { LoadingState } from "../components/ui/LoadingState";
import { PageHeader } from "../components/ui/PageHeader";
import { useAsyncData } from "../hooks/useAsyncData";
import { entriesApi } from "../lib/api/entriesApi";
import { getEntityTypeConfig } from "../features/entity/entityConfig";

async function fetchRelatedEntries(entryIds, signal) {
  const uniqueIds = Array.from(new Set((entryIds || []).map((id) => Number(id)).filter(Boolean)));
  if (!uniqueIds.length) {
    return [];
  }
  const requests = uniqueIds.map((entryId) =>
    entriesApi.get(entryId, { signal }).catch(() => null)
  );
  const rows = await Promise.all(requests);
  return rows
    .filter(Boolean)
    .sort((a, b) => (a.title || "").localeCompare(b.title || ""));
}

export function EntityDetailPage() {
  const { worldId, entityType, entityId } = useParams();
  const config = getEntityTypeConfig(entityType);

  const entityQuery = useAsyncData(
    (signal) => {
      if (!config) {
        return Promise.reject(new Error("Unsupported entity type."));
      }
      return config.get(entityId, { signal });
    },
    [entityType, entityId]
  );

  const relatedEntriesKey = (entityQuery.data?.entry_ids || []).join(",");
  const relatedEntriesQuery = useAsyncData(
    (signal) => fetchRelatedEntries(entityQuery.data?.entry_ids, signal),
    [entityId, relatedEntriesKey]
  );

  if (!config) {
    return (
      <div className="space-y-6">
        <PageHeader title="Entity" description="Unsupported entity type." />
        <ErrorState message="Only character, place, and event views are currently supported." />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <PageHeader
        title={entityQuery.data?.name || `${config.singularLabel} View`}
        description={
          entityQuery.data?.summary || `Review details and linked entries for this ${config.singularLabel.toLowerCase()}.`
        }
        actions={
          <Link to={`/worlds/${worldId}`}>
            <Button variant="ghost">Back to World</Button>
          </Link>
        }
      />

      {entityQuery.loading ? <LoadingState label={`Loading ${config.singularLabel.toLowerCase()}...`} /> : null}
      {entityQuery.error ? <ErrorState message={entityQuery.error} /> : null}

      {entityQuery.data ? (
        <div className="grid gap-6 xl:grid-cols-[2fr_1fr]">
          <Card className="space-y-4">
            <div>
              <p className="text-xs uppercase tracking-[0.12em] text-muted">Summary</p>
              <p className="mt-2 text-sm text-text">{entityQuery.data.summary || "No summary yet."}</p>
            </div>
            <div>
              <p className="text-xs uppercase tracking-[0.12em] text-muted">Notes</p>
              <p className="mt-2 whitespace-pre-wrap text-sm text-text">
                {entityQuery.data.notes || "No notes yet."}
              </p>
            </div>
          </Card>

          <Card className="space-y-3">
            <h3 className="text-lg font-semibold">Linked Entries</h3>
            {relatedEntriesQuery.loading ? <LoadingState label="Loading related entries..." /> : null}
            {relatedEntriesQuery.error ? <ErrorState message={relatedEntriesQuery.error} /> : null}
            {!relatedEntriesQuery.loading && !relatedEntriesQuery.data?.length ? (
              <EmptyState
                title="No linked entries"
                message={`This ${config.singularLabel.toLowerCase()} is not linked to any entries yet.`}
              />
            ) : null}
            <ul className="space-y-2">
              {(relatedEntriesQuery.data || []).map((entry) => (
                <li key={entry.id}>
                  <Link to={`/entries/${entry.id}/edit`} className="block">
                    <div className="rounded-md border border-border bg-surface px-3 py-2 text-sm transition hover:border-accent/60">
                      {entry.title}
                    </div>
                  </Link>
                </li>
              ))}
            </ul>
          </Card>
        </div>
      ) : null}
    </div>
  );
}
