import { Link } from "react-router-dom";
import { Card } from "../../components/ui/Card";
import { ErrorState } from "../../components/ui/ErrorState";
import { LoadingState } from "../../components/ui/LoadingState";
import { clsx } from "../../lib/utils/clsx";

function RelationSection({
  entityType,
  title,
  worldId,
  items,
  selectedIds,
  onToggle,
}) {
  const selectedIdSet = new Set(selectedIds || []);
  const selectedItems = (items || []).filter((item) => selectedIdSet.has(item.id));

  return (
    <section className="space-y-2 rounded-md border border-border bg-surface p-3">
      <div className="flex items-center justify-between gap-2">
        <p className="text-sm font-semibold">{title}</p>
        <p className="text-xs text-muted">{selectedItems.length} linked</p>
      </div>

      {selectedItems.length ? (
        <div className="flex flex-wrap gap-1.5">
          {selectedItems.map((item) => (
            worldId ? (
              <Link
                key={`selected-${entityType}-${item.id}`}
                to={`/worlds/${worldId}/entities/${entityType}/${item.id}`}
                className="rounded-full border border-accent bg-accent/15 px-2 py-0.5 text-xs transition hover:brightness-110"
              >
                {item.name}
              </Link>
            ) : (
              <span
                key={`selected-${entityType}-${item.id}`}
                className="rounded-full border border-accent bg-accent/15 px-2 py-0.5 text-xs"
              >
                {item.name}
              </span>
            )
          ))}
        </div>
      ) : (
        <p className="text-xs text-muted">No linked {title.toLowerCase()} yet.</p>
      )}

      {items?.length ? (
        <div className="max-h-40 overflow-y-auto rounded border border-border/70 bg-panel p-2">
          <div className="flex flex-wrap gap-1.5">
            {items.map((item) => {
              const active = selectedIdSet.has(item.id);
              return (
                <button
                  key={`${entityType}-${item.id}`}
                  type="button"
                  onClick={() => onToggle?.(item.id)}
                  className={clsx(
                    "rounded-full border px-2 py-0.5 text-xs transition",
                    active
                      ? "border-accent bg-accent/15 text-text"
                      : "border-border bg-surface text-muted hover:border-accent/60 hover:text-text"
                  )}
                >
                  {item.name}
                </button>
              );
            })}
          </div>
        </div>
      ) : (
        <p className="text-xs text-muted">No {title.toLowerCase()} found in this world.</p>
      )}
    </section>
  );
}

export function EntryRelationsPanel({
  worldId,
  loading = false,
  relationsLoading = false,
  relationsError = null,
  availableCharacters = [],
  availablePlaces = [],
  availableEvents = [],
  linkedCharacterIds = [],
  linkedPlaceIds = [],
  linkedEventIds = [],
  onToggleCharacter,
  onTogglePlace,
  onToggleEvent,
}) {
  return (
    <Card className="space-y-3">
      <div>
        <h3 className="text-lg font-semibold">Related Entities</h3>
        <p className="mt-1 text-xs text-muted">Link this entry to world entities for cross-references.</p>
      </div>

      {loading || relationsLoading ? <LoadingState label="Loading relation options..." /> : null}
      {relationsError ? <ErrorState message={relationsError} /> : null}

      <RelationSection
        entityType="character"
        title="Characters"
        worldId={worldId}
        items={availableCharacters}
        selectedIds={linkedCharacterIds}
        onToggle={onToggleCharacter}
      />
      <RelationSection
        entityType="place"
        title="Places"
        worldId={worldId}
        items={availablePlaces}
        selectedIds={linkedPlaceIds}
        onToggle={onTogglePlace}
      />
      <RelationSection
        entityType="event"
        title="Events"
        worldId={worldId}
        items={availableEvents}
        selectedIds={linkedEventIds}
        onToggle={onToggleEvent}
      />
    </Card>
  );
}
