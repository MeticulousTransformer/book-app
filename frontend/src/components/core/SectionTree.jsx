import { useEffect, useMemo, useState } from "react";
import { clsx } from "../../lib/utils/clsx";
import { EmptyState } from "../ui/EmptyState";
import { ErrorState } from "../ui/ErrorState";
import { LoadingState } from "../ui/LoadingState";

function sortByOrder(items = []) {
  return [...items].sort((a, b) => {
    if (a.order_index === b.order_index) {
      return a.id - b.id;
    }
    return a.order_index - b.order_index;
  });
}

function normalizeTree(sections = []) {
  return sortByOrder(sections).map((mainSection) => ({
    ...mainSection,
    subsections: sortByOrder(mainSection.subsections || []).map((subsection) => ({
      ...subsection,
      entries: sortByOrder(subsection.entries || []),
    })),
  }));
}

function getEntryPreview(entry) {
  const normalized = (entry.content || "").replace(/\s+/g, " ").trim();
  if (!normalized) {
    return null;
  }
  return normalized.length <= 84 ? normalized : `${normalized.slice(0, 84)}...`;
}

function getNodeKey(type, parentId, id) {
  return `${type}:${parentId ?? "root"}:${id}`;
}

function readDragPayload(event) {
  try {
    const raw = event.dataTransfer?.getData("text/plain");
    if (!raw) {
      return null;
    }
    const payload = JSON.parse(raw);
    if (!payload || !payload.type || payload.id === undefined || payload.id === null) {
      return null;
    }
    return {
      type: payload.type,
      id: payload.id,
      parentId: payload.parentId ?? null,
    };
  } catch {
    return null;
  }
}

function MoveButton({ label, title, disabled, onClick }) {
  return (
    <button
      type="button"
      title={title}
      aria-label={title}
      disabled={disabled}
      onClick={onClick}
      className={clsx(
        "inline-flex h-7 w-7 items-center justify-center rounded border text-xs transition",
        disabled
          ? "cursor-not-allowed border-border/40 bg-surface text-muted/50"
          : "border-border bg-surface text-muted hover:border-accent/50 hover:text-text"
      )}
    >
      {label}
    </button>
  );
}

function ReorderControls({ canMoveUp, canMoveDown, disabled, onMoveUp, onMoveDown }) {
  return (
    <div className="flex items-center gap-1">
      <MoveButton label="Up" title="Move up" disabled={disabled || !canMoveUp} onClick={onMoveUp} />
      <MoveButton
        label="Dn"
        title="Move down"
        disabled={disabled || !canMoveDown}
        onClick={onMoveDown}
      />
    </div>
  );
}

function NodeRow({
  id,
  type,
  parentId,
  level = 0,
  title,
  subtitle,
  active,
  hasChildren,
  expanded,
  onToggle,
  onSelect,
  canMoveUp,
  canMoveDown,
  onMove,
  canDrag,
  dropActive,
  dragDisabled,
  onDragStart,
  onDragEnd,
  onDragOver,
  onDragLeave,
  onDrop,
}) {
  return (
    <div
      draggable={canDrag && !dragDisabled}
      onDragStart={(event) => onDragStart?.(event, { type, parentId, id })}
      onDragEnd={(event) => onDragEnd?.(event, { type, parentId, id })}
      onDragOver={(event) => onDragOver?.(event, { type, parentId, id })}
      onDragLeave={(event) => onDragLeave?.(event, { type, parentId, id })}
      onDrop={(event) => onDrop?.(event, { type, parentId, id })}
      className={clsx(
        "group flex items-start gap-2 rounded-md border px-2 py-2 transition",
        level === 0 ? "" : level === 1 ? "ml-4" : "ml-8",
        active
          ? "border-accent bg-accent/15 text-text"
          : "border-border bg-surface text-text hover:border-accent/50",
        canDrag && !dragDisabled ? "cursor-move" : "",
        dropActive ? "ring-1 ring-accent/80" : ""
      )}
    >
      {hasChildren ? (
        <button
          type="button"
          onClick={onToggle}
          aria-label={expanded ? "Collapse section" : "Expand section"}
          className="inline-flex h-6 w-6 flex-none items-center justify-center rounded border border-border bg-panel text-muted transition hover:border-accent/50 hover:text-text"
        >
          {expanded ? "-" : "+"}
        </button>
      ) : (
        <span className="inline-block h-6 w-6 flex-none" aria-hidden />
      )}

      <button type="button" onClick={onSelect} className="min-w-0 flex-1 text-left">
        <p className="truncate text-sm font-medium">{title}</p>
        {subtitle ? <p className="mt-0.5 truncate text-xs text-muted">{subtitle}</p> : null}
      </button>

      <div className="shrink-0 opacity-70 transition group-hover:opacity-100">
        <ReorderControls
          canMoveUp={canMoveUp}
          canMoveDown={canMoveDown}
          disabled={dragDisabled}
          onMoveUp={() => onMove?.("up")}
          onMoveDown={() => onMove?.("down")}
        />
      </div>
    </div>
  );
}

export function SectionTree({
  sections = [],
  loading = false,
  loadingError = null,
  reorderError = null,
  reordering = false,
  onRetry,
  activeMainSectionId,
  activeSubsectionId,
  activeEntryId,
  onMainSectionSelect,
  onSubsectionSelect,
  onEntrySelect,
  onMoveNode,
  onReorderByDrag,
  className,
  emptyTitle = "No sections yet",
  emptyMessage = "Create your first main section to start structuring this book.",
}) {
  const tree = useMemo(() => normalizeTree(sections), [sections]);
  const [expandedMain, setExpandedMain] = useState({});
  const [expandedSubsections, setExpandedSubsections] = useState({});
  const [dragOverKey, setDragOverKey] = useState(null);

  useEffect(() => {
    setExpandedMain((current) => {
      const next = {};
      tree.forEach((mainSection) => {
        next[mainSection.id] = current[mainSection.id] ?? true;
      });
      return next;
    });
    setExpandedSubsections((current) => {
      const next = {};
      tree.forEach((mainSection) => {
        (mainSection.subsections || []).forEach((subsection) => {
          next[subsection.id] = current[subsection.id] ?? true;
        });
      });
      return next;
    });
  }, [tree]);

  useEffect(() => {
    if (activeMainSectionId !== undefined && activeMainSectionId !== null) {
      setExpandedMain((current) => ({
        ...current,
        [activeMainSectionId]: true,
      }));
    }
  }, [activeMainSectionId]);

  useEffect(() => {
    if (activeSubsectionId !== undefined && activeSubsectionId !== null) {
      setExpandedSubsections((current) => ({
        ...current,
        [activeSubsectionId]: true,
      }));
    }
  }, [activeSubsectionId]);

  const handleDragStart = (event, payload) => {
    if (!onReorderByDrag || reordering) {
      return;
    }
    event.dataTransfer.effectAllowed = "move";
    event.dataTransfer.setData(
      "text/plain",
      JSON.stringify({
        type: payload.type,
        parentId: payload.parentId ?? null,
        id: payload.id,
      })
    );
  };

  const handleDragOver = (event, payload) => {
    if (!onReorderByDrag || reordering) {
      return;
    }
    event.preventDefault();
    event.dataTransfer.dropEffect = "move";
    setDragOverKey(getNodeKey(payload.type, payload.parentId, payload.id));
  };

  const handleDragEnd = () => {
    setDragOverKey(null);
  };

  const handleDragLeave = (_, payload) => {
    const key = getNodeKey(payload.type, payload.parentId, payload.id);
    setDragOverKey((current) => (current === key ? null : current));
  };

  const handleDrop = async (event, target) => {
    if (!onReorderByDrag || reordering) {
      return;
    }
    event.preventDefault();
    setDragOverKey(null);
    const source = readDragPayload(event);
    if (!source) {
      return;
    }
    if (source.type !== target.type) {
      return;
    }
    if ((source.parentId ?? null) !== (target.parentId ?? null)) {
      return;
    }
    if (source.id === target.id) {
      return;
    }
    await onReorderByDrag({
      type: target.type,
      parentId: target.parentId ?? null,
      dragId: source.id,
      targetId: target.id,
    });
  };

  if (loading) {
    return (
      <div className={className}>
        <LoadingState label="Loading section tree..." />
      </div>
    );
  }

  if (loadingError) {
    return (
      <div className={clsx("space-y-3", className)}>
        <ErrorState message={loadingError} />
        {onRetry ? (
          <button
            type="button"
            onClick={onRetry}
            className="inline-flex items-center rounded-md border border-border bg-surface px-3 py-2 text-sm text-text transition hover:border-accent/50"
          >
            Retry
          </button>
        ) : null}
      </div>
    );
  }

  if (!tree.length) {
    return (
      <div className={className}>
        <EmptyState title={emptyTitle} message={emptyMessage} />
      </div>
    );
  }

  return (
    <div className={clsx("space-y-3", className)}>
      {reorderError ? <ErrorState message={reorderError} /> : null}
      {tree.map((mainSection, mainIndex) => {
        const subsections = mainSection.subsections || [];
        const mainExpanded = expandedMain[mainSection.id] ?? true;
        const mainDropKey = getNodeKey("main", null, mainSection.id);
        return (
          <div key={mainSection.id} className="space-y-1 rounded-lg border border-border/80 bg-panel p-2">
            <NodeRow
              id={mainSection.id}
              type="main"
              parentId={null}
              level={0}
              title={mainSection.title}
              subtitle={mainSection.summary}
              active={activeMainSectionId === mainSection.id}
              hasChildren={subsections.length > 0}
              expanded={mainExpanded}
              onToggle={() =>
                setExpandedMain((current) => ({
                  ...current,
                  [mainSection.id]: !(current[mainSection.id] ?? true),
                }))
              }
              onSelect={() => onMainSectionSelect?.(mainSection)}
              canMoveUp={mainIndex > 0}
              canMoveDown={mainIndex < tree.length - 1}
              onMove={(direction) =>
                onMoveNode?.({
                  type: "main",
                  parentId: null,
                  id: mainSection.id,
                  direction,
                })
              }
              canDrag={Boolean(onReorderByDrag) && tree.length > 1}
              dropActive={dragOverKey === mainDropKey}
              dragDisabled={reordering}
              onDragStart={handleDragStart}
              onDragEnd={handleDragEnd}
              onDragOver={handleDragOver}
              onDragLeave={handleDragLeave}
              onDrop={handleDrop}
            />

            {mainExpanded ? (
              <div className="space-y-1">
                {subsections.map((subsection, subsectionIndex) => {
                  const entries = subsection.entries || [];
                  const subsectionExpanded = expandedSubsections[subsection.id] ?? true;
                  const subsectionDropKey = getNodeKey(
                    "subsection",
                    mainSection.id,
                    subsection.id
                  );
                  return (
                    <div key={subsection.id} className="space-y-1">
                      <NodeRow
                        id={subsection.id}
                        type="subsection"
                        parentId={mainSection.id}
                        level={1}
                        title={subsection.title}
                        subtitle={subsection.summary}
                        active={activeSubsectionId === subsection.id}
                        hasChildren={entries.length > 0}
                        expanded={subsectionExpanded}
                        onToggle={() =>
                          setExpandedSubsections((current) => ({
                            ...current,
                            [subsection.id]: !(current[subsection.id] ?? true),
                          }))
                        }
                        onSelect={() => onSubsectionSelect?.(subsection, mainSection)}
                        canMoveUp={subsectionIndex > 0}
                        canMoveDown={subsectionIndex < subsections.length - 1}
                        onMove={(direction) =>
                          onMoveNode?.({
                            type: "subsection",
                            parentId: mainSection.id,
                            id: subsection.id,
                            direction,
                          })
                        }
                        canDrag={Boolean(onReorderByDrag) && subsections.length > 1}
                        dropActive={dragOverKey === subsectionDropKey}
                        dragDisabled={reordering}
                        onDragStart={handleDragStart}
                        onDragEnd={handleDragEnd}
                        onDragOver={handleDragOver}
                        onDragLeave={handleDragLeave}
                        onDrop={handleDrop}
                      />

                      {subsectionExpanded ? (
                        <div className="space-y-1">
                          {entries.map((entry, entryIndex) => {
                            const entryDropKey = getNodeKey("entry", subsection.id, entry.id);
                            return (
                              <NodeRow
                                key={entry.id}
                                id={entry.id}
                                type="entry"
                                parentId={subsection.id}
                                level={2}
                                title={entry.title}
                                subtitle={getEntryPreview(entry)}
                                active={activeEntryId === entry.id}
                                hasChildren={false}
                                expanded={false}
                                onSelect={() =>
                                  onEntrySelect?.(entry, {
                                    mainSection,
                                    subsection,
                                  })
                                }
                                canMoveUp={entryIndex > 0}
                                canMoveDown={entryIndex < entries.length - 1}
                                onMove={(direction) =>
                                  onMoveNode?.({
                                    type: "entry",
                                    parentId: subsection.id,
                                    id: entry.id,
                                    direction,
                                  })
                                }
                                canDrag={Boolean(onReorderByDrag) && entries.length > 1}
                                dropActive={dragOverKey === entryDropKey}
                                dragDisabled={reordering}
                                onDragStart={handleDragStart}
                                onDragEnd={handleDragEnd}
                                onDragOver={handleDragOver}
                                onDragLeave={handleDragLeave}
                                onDrop={handleDrop}
                              />
                            );
                          })}
                        </div>
                      ) : null}
                    </div>
                  );
                })}
              </div>
            ) : null}
          </div>
        );
      })}
    </div>
  );
}
