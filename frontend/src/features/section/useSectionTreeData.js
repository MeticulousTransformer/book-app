import { useCallback, useEffect, useMemo, useState } from "react";
import { entriesApi } from "../../lib/api/entriesApi";
import { sectionsApi } from "../../lib/api/sectionsApi";

function sortByOrder(items) {
  return [...(items || [])].sort((a, b) => {
    if (a.order_index === b.order_index) {
      return a.id - b.id;
    }
    return a.order_index - b.order_index;
  });
}

async function fetchSectionTree(bookId, signal) {
  const mainSections = sortByOrder(await sectionsApi.listMainSections(bookId, undefined, { signal }));
  const subsectionGroups = await Promise.all(
    mainSections.map((mainSection) => sectionsApi.listSubsections(mainSection.id, undefined, { signal }))
  );

  return Promise.all(
    mainSections.map(async (mainSection, index) => {
      const subsections = sortByOrder(subsectionGroups[index]);
      const entryGroups = await Promise.all(
        subsections.map((subsection) =>
          entriesApi.listBySubsection(subsection.id, undefined, { signal })
        )
      );

      return {
        ...mainSection,
        subsections: subsections.map((subsection, subsectionIndex) => ({
          ...subsection,
          entries: sortByOrder(entryGroups[subsectionIndex]),
        })),
      };
    })
  );
}

function reorderWithinList(ids, movingId, targetId) {
  const fromIndex = ids.indexOf(movingId);
  const toIndex = ids.indexOf(targetId);
  if (fromIndex < 0 || toIndex < 0 || fromIndex === toIndex) {
    return null;
  }

  const next = [...ids];
  const [moved] = next.splice(fromIndex, 1);
  next.splice(toIndex, 0, moved);
  return next;
}

function swapByDirection(ids, movingId, direction) {
  const index = ids.indexOf(movingId);
  if (index < 0) {
    return null;
  }
  const nextIndex = direction === "up" ? index - 1 : index + 1;
  if (nextIndex < 0 || nextIndex >= ids.length) {
    return null;
  }
  const next = [...ids];
  [next[index], next[nextIndex]] = [next[nextIndex], next[index]];
  return next;
}

function findEntrySiblings(tree, subsectionId) {
  for (const mainSection of tree) {
    const subsection = (mainSection.subsections || []).find((item) => item.id === subsectionId);
    if (subsection) {
      return sortByOrder(subsection.entries || []);
    }
  }
  return [];
}

function findSiblingIds(tree, type, parentId) {
  if (type === "main") {
    return sortByOrder(tree).map((item) => item.id);
  }
  if (type === "subsection") {
    const mainSection = tree.find((item) => item.id === parentId);
    return sortByOrder(mainSection?.subsections || []).map((item) => item.id);
  }
  if (type === "entry") {
    return findEntrySiblings(tree, parentId).map((item) => item.id);
  }
  return [];
}

async function callReorderApi(bookId, type, parentId, orderedIds) {
  if (type === "main") {
    await sectionsApi.reorderMainSections(bookId, orderedIds);
    return;
  }
  if (type === "subsection") {
    await sectionsApi.reorderSubsections(parentId, orderedIds);
    return;
  }
  if (type === "entry") {
    await entriesApi.reorderEntries(parentId, orderedIds);
  }
}

export function useSectionTreeData(bookId) {
  const [tree, setTree] = useState([]);
  const [loading, setLoading] = useState(true);
  const [loadingError, setLoadingError] = useState(null);
  const [reorderError, setReorderError] = useState(null);
  const [reordering, setReordering] = useState(false);
  const [refreshToken, setRefreshToken] = useState(0);

  const refresh = useCallback(() => {
    setRefreshToken((current) => current + 1);
  }, []);

  useEffect(() => {
    if (!bookId) {
      setTree([]);
      setLoading(false);
      setLoadingError(null);
      return undefined;
    }

    const controller = new AbortController();
    let mounted = true;

    async function loadTree() {
      setLoading(true);
      setLoadingError(null);
      try {
        const nextTree = await fetchSectionTree(bookId, controller.signal);
        if (mounted) {
          setTree(nextTree);
        }
      } catch (error) {
        if (mounted && error?.name !== "AbortError") {
          setLoadingError(error?.message || "Could not load section tree.");
          setTree([]);
        }
      } finally {
        if (mounted) {
          setLoading(false);
        }
      }
    }

    loadTree();
    return () => {
      mounted = false;
      controller.abort();
    };
  }, [bookId, refreshToken]);

  const applyOrder = useCallback(
    async (type, parentId, orderedIds) => {
      if (!bookId) {
        return;
      }
      if (!orderedIds || orderedIds.length < 2) {
        return;
      }
      setReordering(true);
      setReorderError(null);
      try {
        await callReorderApi(bookId, type, parentId, orderedIds);
        refresh();
      } catch (error) {
        setReorderError(error?.message || "Could not reorder sections.");
      } finally {
        setReordering(false);
      }
    },
    [bookId, refresh]
  );

  const moveNode = useCallback(
    async ({ type, parentId = null, id, direction }) => {
      const siblingIds = findSiblingIds(tree, type, parentId);
      const orderedIds = swapByDirection(siblingIds, id, direction);
      if (!orderedIds) {
        return;
      }
      await applyOrder(type, parentId, orderedIds);
    },
    [applyOrder, tree]
  );

  const reorderByDrag = useCallback(
    async ({ type, parentId = null, dragId, targetId }) => {
      const siblingIds = findSiblingIds(tree, type, parentId);
      const orderedIds = reorderWithinList(siblingIds, dragId, targetId);
      if (!orderedIds) {
        return;
      }
      await applyOrder(type, parentId, orderedIds);
    },
    [applyOrder, tree]
  );

  const hasData = useMemo(() => tree.length > 0, [tree]);

  return {
    tree,
    hasData,
    loading,
    loadingError,
    reorderError,
    reordering,
    refresh,
    moveNode,
    reorderByDrag,
  };
}
