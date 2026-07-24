import { useEffect, useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import { SectionTree } from "../../components/core/SectionTree";
import { Card } from "../../components/ui/Card";
import { ErrorState } from "../../components/ui/ErrorState";
import { Button } from "../../components/ui/Button";
import { useSectionTreeData } from "./useSectionTreeData";

function collectTreeStats(tree) {
  let subsectionCount = 0;
  let entryCount = 0;

  tree.forEach((mainSection) => {
    const subsections = mainSection.subsections || [];
    subsectionCount += subsections.length;
    subsections.forEach((subsection) => {
      entryCount += (subsection.entries || []).length;
    });
  });

  return {
    mainCount: tree.length,
    subsectionCount,
    entryCount,
  };
}

function buildIdSets(tree) {
  const mainIds = new Set();
  const subsectionIds = new Set();
  const entryIds = new Set();

  tree.forEach((mainSection) => {
    mainIds.add(mainSection.id);
    (mainSection.subsections || []).forEach((subsection) => {
      subsectionIds.add(subsection.id);
      (subsection.entries || []).forEach((entry) => {
        entryIds.add(entry.id);
      });
    });
  });

  return { mainIds, subsectionIds, entryIds };
}

export function SectionTreePanel({ bookId }) {
  const navigate = useNavigate();
  const {
    tree,
    loading,
    loadingError,
    reorderError,
    reordering,
    refresh,
    moveNode,
    reorderByDrag,
  } = useSectionTreeData(bookId);

  const [activeMainSectionId, setActiveMainSectionId] = useState(null);
  const [activeSubsectionId, setActiveSubsectionId] = useState(null);
  const [activeEntryId, setActiveEntryId] = useState(null);

  useEffect(() => {
    const { mainIds, subsectionIds, entryIds } = buildIdSets(tree);
    setActiveMainSectionId((current) =>
      current !== null && !mainIds.has(current) ? null : current
    );
    setActiveSubsectionId((current) =>
      current !== null && !subsectionIds.has(current) ? null : current
    );
    setActiveEntryId((current) => (current !== null && !entryIds.has(current) ? null : current));
  }, [tree]);

  const stats = useMemo(() => collectTreeStats(tree), [tree]);

  if (!bookId) {
    return (
      <Card>
        <h3 className="text-lg font-semibold">Section Tree</h3>
        <div className="mt-3">
          <ErrorState message="Book id is missing, so the section tree cannot be loaded." />
        </div>
      </Card>
    );
  }

  return (
    <Card className="space-y-4">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <h3 className="text-lg font-semibold">Section Tree</h3>
          <p className="mt-1 text-xs text-muted">
            Collapse branches, reorder siblings, and open entries for editing.
          </p>
        </div>
        <Button variant="ghost" onClick={refresh} disabled={loading || reordering}>
          {reordering ? "Saving order..." : "Refresh"}
        </Button>
      </div>

      <div className="flex flex-wrap gap-2 text-xs text-muted">
        <span className="rounded border border-border bg-surface px-2 py-1">
          {stats.mainCount} main sections
        </span>
        <span className="rounded border border-border bg-surface px-2 py-1">
          {stats.subsectionCount} subsections
        </span>
        <span className="rounded border border-border bg-surface px-2 py-1">
          {stats.entryCount} entries
        </span>
      </div>

      <SectionTree
        sections={tree}
        loading={loading}
        loadingError={loadingError}
        reorderError={reorderError}
        reordering={reordering}
        onRetry={refresh}
        activeMainSectionId={activeMainSectionId}
        activeSubsectionId={activeSubsectionId}
        activeEntryId={activeEntryId}
        onMainSectionSelect={(mainSection) => {
          setActiveMainSectionId(mainSection.id);
          setActiveSubsectionId(null);
          setActiveEntryId(null);
        }}
        onSubsectionSelect={(subsection, mainSection) => {
          setActiveMainSectionId(mainSection?.id ?? subsection.main_section_id ?? null);
          setActiveSubsectionId(subsection.id);
          setActiveEntryId(null);
        }}
        onEntrySelect={(entry, context) => {
          setActiveMainSectionId((current) => context?.mainSection?.id ?? current);
          setActiveSubsectionId(context?.subsection?.id ?? entry.subsection_id ?? null);
          setActiveEntryId(entry.id);
          navigate(`/entries/${entry.id}/edit`);
        }}
        onMoveNode={moveNode}
        onReorderByDrag={reorderByDrag}
      />

      <p className="text-xs text-muted">
        Drag-and-drop works within the same level. If drag-and-drop is unavailable, use move up/down
        controls.
      </p>
    </Card>
  );
}
