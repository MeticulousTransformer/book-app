import { Link, useParams } from "react-router-dom";
import { useMemo, useState } from "react";
import { ConfirmDeleteModal } from "../components/core/ConfirmDeleteModal";
import { Button } from "../components/ui/Button";
import { Card } from "../components/ui/Card";
import { EmptyState } from "../components/ui/EmptyState";
import { ErrorState } from "../components/ui/ErrorState";
import { Input } from "../components/ui/Input";
import { LoadingState } from "../components/ui/LoadingState";
import { PageHeader } from "../components/ui/PageHeader";
import { useSectionTreeData } from "../features/section/useSectionTreeData";
import { useAsyncData } from "../hooks/useAsyncData";
import { booksApi } from "../lib/api/booksApi";
import { entriesApi } from "../lib/api/entriesApi";
import { sectionsApi } from "../lib/api/sectionsApi";

function normalizeText(value) {
  const trimmed = (value || "").trim();
  return trimmed ? trimmed : null;
}

function getSubsectionOptions(tree) {
  return (tree || []).flatMap((mainSection) =>
    (mainSection.subsections || []).map((subsection) => ({
      id: subsection.id,
      title: subsection.title,
      mainSectionTitle: mainSection.title,
    }))
  );
}

function findMainSection(tree, mainSectionId) {
  return (tree || []).find((item) => item.id === Number(mainSectionId)) || null;
}

function findSubsection(tree, subsectionId) {
  for (const mainSection of tree || []) {
    const subsection = (mainSection.subsections || []).find(
      (item) => item.id === Number(subsectionId)
    );
    if (subsection) {
      return subsection;
    }
  }
  return null;
}

export function BookDashboardPage() {
  const { worldId, bookId } = useParams();
  const bookIdNumber = Number(bookId);

  const [createMainTitle, setCreateMainTitle] = useState("");
  const [createMainSummary, setCreateMainSummary] = useState("");
  const [createSubTitle, setCreateSubTitle] = useState("");
  const [createSubSummary, setCreateSubSummary] = useState("");
  const [createEntryTitle, setCreateEntryTitle] = useState("");
  const [createEntryContent, setCreateEntryContent] = useState("");
  const [selectedMainSectionId, setSelectedMainSectionId] = useState("");
  const [selectedSubsectionId, setSelectedSubsectionId] = useState("");

  const [createLoading, setCreateLoading] = useState(false);
  const [createError, setCreateError] = useState(null);
  const [deleteError, setDeleteError] = useState(null);

  const [deleteTarget, setDeleteTarget] = useState(null);
  const [deleteLoading, setDeleteLoading] = useState(false);

  const bookQuery = useAsyncData((signal) => booksApi.get(bookId, { signal }), [bookId]);
  const treeQuery = useSectionTreeData(bookId);

  const subsectionOptions = useMemo(() => getSubsectionOptions(treeQuery.tree), [treeQuery.tree]);
  const selectedMainSection = useMemo(
    () => findMainSection(treeQuery.tree, selectedMainSectionId),
    [selectedMainSectionId, treeQuery.tree]
  );
  const selectedSubsection = useMemo(
    () => findSubsection(treeQuery.tree, selectedSubsectionId),
    [selectedSubsectionId, treeQuery.tree]
  );

  async function createMainSection(event) {
    event.preventDefault();
    if (!createMainTitle.trim() || !Number.isInteger(bookIdNumber) || bookIdNumber <= 0) {
      return;
    }
    setCreateLoading(true);
    setCreateError(null);
    try {
      await sectionsApi.createMainSection(bookIdNumber, {
        book_id: bookIdNumber,
        title: createMainTitle.trim(),
        summary: normalizeText(createMainSummary),
        order_index: treeQuery.tree.length,
      });
      setCreateMainTitle("");
      setCreateMainSummary("");
      treeQuery.refresh();
    } catch (error) {
      setCreateError(error?.message || "Could not create main section.");
    } finally {
      setCreateLoading(false);
    }
  }

  async function createSubsection(event) {
    event.preventDefault();
    const parentMainId = Number(selectedMainSectionId);
    if (!createSubTitle.trim() || !Number.isInteger(parentMainId) || parentMainId <= 0) {
      return;
    }
    setCreateLoading(true);
    setCreateError(null);
    try {
      await sectionsApi.createSubsection(parentMainId, {
        main_section_id: parentMainId,
        title: createSubTitle.trim(),
        summary: normalizeText(createSubSummary),
        order_index: selectedMainSection?.subsections?.length || 0,
      });
      setCreateSubTitle("");
      setCreateSubSummary("");
      treeQuery.refresh();
    } catch (error) {
      setCreateError(error?.message || "Could not create subsection.");
    } finally {
      setCreateLoading(false);
    }
  }

  async function createEntry(event) {
    event.preventDefault();
    const parentSubId = Number(selectedSubsectionId);
    if (!createEntryTitle.trim() || !Number.isInteger(parentSubId) || parentSubId <= 0) {
      return;
    }
    setCreateLoading(true);
    setCreateError(null);
    try {
      await entriesApi.create(parentSubId, {
        subsection_id: parentSubId,
        title: createEntryTitle.trim(),
        content: normalizeText(createEntryContent),
        order_index: selectedSubsection?.entries?.length || 0,
        character_ids: [],
        place_ids: [],
        event_ids: [],
        faction_ids: [],
        item_ids: [],
        image_asset_ids: [],
        tag_ids: [],
      });
      setCreateEntryTitle("");
      setCreateEntryContent("");
      treeQuery.refresh();
    } catch (error) {
      setCreateError(error?.message || "Could not create entry.");
    } finally {
      setCreateLoading(false);
    }
  }

  async function confirmDelete() {
    if (!deleteTarget) {
      return;
    }
    setDeleteLoading(true);
    setDeleteError(null);
    try {
      if (deleteTarget.type === "main") {
        await sectionsApi.deleteMainSection(deleteTarget.id, { force: true });
      } else if (deleteTarget.type === "subsection") {
        await sectionsApi.deleteSubsection(deleteTarget.id, { force: true });
      } else if (deleteTarget.type === "entry") {
        await entriesApi.delete(deleteTarget.id);
      }
      setDeleteTarget(null);
      treeQuery.refresh();
    } catch (error) {
      setDeleteError(error?.message || "Delete failed.");
    } finally {
      setDeleteLoading(false);
    }
  }

  return (
    <div className="space-y-6">
      <PageHeader
        title={bookQuery.data ? bookQuery.data.title : "Book Dashboard"}
        description={bookQuery.data?.summary || "Build your section structure and start writing entries."}
        actions={
          <Link to={`/worlds/${worldId}/books/${bookId}/sections`}>
            <Button variant="ghost">Open Section Explorer</Button>
          </Link>
        }
      />

      {bookQuery.loading ? <LoadingState label="Loading book..." /> : null}
      {bookQuery.error ? <ErrorState message={bookQuery.error} /> : null}
      {deleteError ? <ErrorState message={deleteError} /> : null}

      <div className="grid gap-6 xl:grid-cols-3">
        <Card>
          <form className="space-y-3" onSubmit={createMainSection}>
            <h3 className="text-lg font-semibold">Create Main Section</h3>
            <Input
              value={createMainTitle}
              onChange={(event) => setCreateMainTitle(event.target.value)}
              placeholder="Main section title"
              required
            />
            <textarea
              value={createMainSummary}
              onChange={(event) => setCreateMainSummary(event.target.value)}
              placeholder="Summary (optional)"
              className="min-h-[100px] w-full rounded-md border border-border bg-surface p-3 text-sm text-text outline-none transition focus:border-accent"
            />
            <Button type="submit" disabled={createLoading || !createMainTitle.trim()}>
              {createLoading ? "Saving..." : "Create Main Section"}
            </Button>
          </form>
        </Card>

        <Card>
          <form className="space-y-3" onSubmit={createSubsection}>
            <h3 className="text-lg font-semibold">Create Subsection</h3>
            <label className="block">
              <span className="mb-1 block text-xs text-muted">Parent main section</span>
              <select
                value={selectedMainSectionId}
                onChange={(event) => setSelectedMainSectionId(event.target.value)}
                className="w-full rounded-md border border-border bg-surface px-3 py-2 text-sm text-text outline-none transition focus:border-accent"
                required
              >
                <option value="">Select main section</option>
                {(treeQuery.tree || []).map((mainSection) => (
                  <option key={mainSection.id} value={mainSection.id}>
                    {mainSection.title}
                  </option>
                ))}
              </select>
            </label>
            <Input
              value={createSubTitle}
              onChange={(event) => setCreateSubTitle(event.target.value)}
              placeholder="Subsection title"
              required
            />
            <textarea
              value={createSubSummary}
              onChange={(event) => setCreateSubSummary(event.target.value)}
              placeholder="Summary (optional)"
              className="min-h-[100px] w-full rounded-md border border-border bg-surface p-3 text-sm text-text outline-none transition focus:border-accent"
            />
            <Button
              type="submit"
              disabled={createLoading || !createSubTitle.trim() || !selectedMainSectionId}
            >
              {createLoading ? "Saving..." : "Create Subsection"}
            </Button>
          </form>
        </Card>

        <Card>
          <form className="space-y-3" onSubmit={createEntry}>
            <h3 className="text-lg font-semibold">Create Entry</h3>
            <label className="block">
              <span className="mb-1 block text-xs text-muted">Parent subsection</span>
              <select
                value={selectedSubsectionId}
                onChange={(event) => setSelectedSubsectionId(event.target.value)}
                className="w-full rounded-md border border-border bg-surface px-3 py-2 text-sm text-text outline-none transition focus:border-accent"
                required
              >
                <option value="">Select subsection</option>
                {subsectionOptions.map((subsection) => (
                  <option key={subsection.id} value={subsection.id}>
                    {subsection.mainSectionTitle} / {subsection.title}
                  </option>
                ))}
              </select>
            </label>
            <Input
              value={createEntryTitle}
              onChange={(event) => setCreateEntryTitle(event.target.value)}
              placeholder="Entry title"
              required
            />
            <textarea
              value={createEntryContent}
              onChange={(event) => setCreateEntryContent(event.target.value)}
              placeholder="Entry content (optional)"
              className="min-h-[100px] w-full rounded-md border border-border bg-surface p-3 text-sm text-text outline-none transition focus:border-accent"
            />
            <Button
              type="submit"
              disabled={createLoading || !createEntryTitle.trim() || !selectedSubsectionId}
            >
              {createLoading ? "Saving..." : "Create Entry"}
            </Button>
          </form>
        </Card>
      </div>

      {createError ? <ErrorState message={createError} /> : null}

      <Card className="space-y-3">
        <div className="flex items-center justify-between">
          <h3 className="text-lg font-semibold">Structure</h3>
          <Button variant="ghost" onClick={treeQuery.refresh} disabled={treeQuery.loading}>
            Refresh
          </Button>
        </div>
        {treeQuery.loading ? <LoadingState label="Loading structure..." /> : null}
        {treeQuery.loadingError ? <ErrorState message={treeQuery.loadingError} /> : null}
        {!treeQuery.loading && !treeQuery.loadingError && !treeQuery.tree.length ? (
          <EmptyState
            title="No sections yet"
            message="Create a main section, subsection, and entry to start writing."
          />
        ) : null}

        <div className="space-y-3">
          {treeQuery.tree.map((mainSection) => (
            <div key={mainSection.id} className="rounded-md border border-border bg-surface p-3">
              <div className="flex items-start justify-between gap-3">
                <div>
                  <p className="font-semibold">{mainSection.title}</p>
                  <p className="text-sm text-muted">{mainSection.summary || "No summary yet."}</p>
                </div>
                <Button
                  variant="ghost"
                  className="border-red-500/40 text-red-300 hover:bg-red-500/15"
                  onClick={() =>
                    setDeleteTarget({
                      type: "main",
                      id: mainSection.id,
                      label: mainSection.title,
                    })
                  }
                >
                  Delete
                </Button>
              </div>

              <div className="mt-3 space-y-2">
                {(mainSection.subsections || []).map((subsection) => (
                  <div key={subsection.id} className="ml-4 rounded border border-border/70 bg-panel p-3">
                    <div className="flex items-start justify-between gap-3">
                      <div>
                        <p className="font-medium">{subsection.title}</p>
                        <p className="text-sm text-muted">{subsection.summary || "No summary yet."}</p>
                      </div>
                      <Button
                        variant="ghost"
                        className="border-red-500/40 text-red-300 hover:bg-red-500/15"
                        onClick={() =>
                          setDeleteTarget({
                            type: "subsection",
                            id: subsection.id,
                            label: subsection.title,
                          })
                        }
                      >
                        Delete
                      </Button>
                    </div>

                    <ul className="mt-3 space-y-2">
                      {(subsection.entries || []).map((entry) => (
                        <li
                          key={entry.id}
                          className="ml-4 flex items-center justify-between gap-3 rounded border border-border bg-surface px-3 py-2"
                        >
                          <Link to={`/entries/${entry.id}/edit`} className="text-sm hover:text-accent">
                            {entry.title}
                          </Link>
                          <Button
                            variant="ghost"
                            className="border-red-500/40 text-red-300 hover:bg-red-500/15"
                            onClick={() =>
                              setDeleteTarget({
                                type: "entry",
                                id: entry.id,
                                label: entry.title,
                              })
                            }
                          >
                            Delete
                          </Button>
                        </li>
                      ))}
                    </ul>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      </Card>

      <ConfirmDeleteModal
        open={Boolean(deleteTarget)}
        title="Delete Item"
        message={
          deleteTarget
            ? deleteTarget.type === "entry"
              ? `Delete entry "${deleteTarget.label}"?`
              : `Delete "${deleteTarget.label}" and nested content?`
            : "Delete this item?"
        }
        loading={deleteLoading}
        onCancel={() => setDeleteTarget(null)}
        onConfirm={confirmDelete}
      />
    </div>
  );
}

