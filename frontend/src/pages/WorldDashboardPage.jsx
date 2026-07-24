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
import { StatGrid } from "../features/dashboard/StatGrid";
import { useAsyncData } from "../hooks/useAsyncData";
import { booksApi } from "../lib/api/booksApi";
import { entitiesApi } from "../lib/api/entitiesApi";
import { worldsApi } from "../lib/api/worldsApi";

function normalizeText(value) {
  const trimmed = (value || "").trim();
  return trimmed ? trimmed : null;
}

export function WorldDashboardPage() {
  const { worldId } = useParams();
  const worldIdNumber = Number(worldId);
  const [refreshToken, setRefreshToken] = useState(0);

  const [title, setTitle] = useState("");
  const [summary, setSummary] = useState("");
  const [createLoading, setCreateLoading] = useState(false);
  const [createError, setCreateError] = useState(null);

  const [deleteTarget, setDeleteTarget] = useState(null);
  const [deleteLoading, setDeleteLoading] = useState(false);
  const [deleteError, setDeleteError] = useState(null);

  const worldQuery = useAsyncData((signal) => worldsApi.get(worldId, { signal }), [worldId, refreshToken]);
  const booksQuery = useAsyncData(
    (signal) => booksApi.listByWorld(worldId, undefined, { signal }),
    [worldId, refreshToken]
  );
  const charactersQuery = useAsyncData(
    (signal) => entitiesApi.listCharacters(worldId, undefined, { signal }),
    [worldId, refreshToken]
  );
  const placesQuery = useAsyncData(
    (signal) => entitiesApi.listPlaces(worldId, undefined, { signal }),
    [worldId, refreshToken]
  );

  const stats = useMemo(
    () => [
      { label: "Books", value: booksQuery.data?.length ?? "-", hint: "structure" },
      { label: "Characters", value: charactersQuery.data?.length ?? "-", hint: "entity" },
      { label: "Places", value: placesQuery.data?.length ?? "-", hint: "entity" },
      { label: "World ID", value: worldId ?? "-", hint: "scope" },
    ],
    [booksQuery.data, charactersQuery.data, placesQuery.data, worldId]
  );

  function refresh() {
    setRefreshToken((current) => current + 1);
  }

  async function submitBook(event) {
    event.preventDefault();
    if (!title.trim() || !Number.isInteger(worldIdNumber) || worldIdNumber <= 0) {
      return;
    }
    setCreateLoading(true);
    setCreateError(null);
    try {
      await booksApi.create(worldIdNumber, {
        world_id: worldIdNumber,
        title: title.trim(),
        summary: normalizeText(summary),
        order_index: booksQuery.data?.length || 0,
      });
      setTitle("");
      setSummary("");
      refresh();
    } catch (error) {
      setCreateError(error?.message || "Could not create book.");
    } finally {
      setCreateLoading(false);
    }
  }

  async function confirmDeleteBook() {
    if (!deleteTarget) {
      return;
    }
    setDeleteLoading(true);
    setDeleteError(null);
    try {
      await booksApi.delete(deleteTarget.id, { force: true });
      setDeleteTarget(null);
      refresh();
    } catch (error) {
      setDeleteError(error?.message || "Could not delete book.");
    } finally {
      setDeleteLoading(false);
    }
  }

  return (
    <div className="space-y-6">
      <PageHeader
        title={worldQuery.data ? worldQuery.data.name : "World Dashboard"}
        description={worldQuery.data?.description || "Manage books and worldbuilding structure."}
      />

      <StatGrid stats={stats} />

      {worldQuery.loading ? <LoadingState label="Loading world details..." /> : null}
      {worldQuery.error ? <ErrorState message={worldQuery.error} /> : null}

      <div className="grid gap-6 xl:grid-cols-[1fr_2fr]">
        <Card>
          <form className="space-y-3" onSubmit={submitBook}>
            <h3 className="text-lg font-semibold">Create Book</h3>
            <Input
              value={title}
              onChange={(event) => setTitle(event.target.value)}
              placeholder="Book title"
              required
            />
            <textarea
              value={summary}
              onChange={(event) => setSummary(event.target.value)}
              placeholder="Book summary (optional)"
              className="min-h-[120px] w-full rounded-md border border-border bg-surface p-3 text-sm text-text outline-none transition focus:border-accent"
            />
            {createError ? <ErrorState message={createError} /> : null}
            <Button type="submit" disabled={createLoading || !title.trim()}>
              {createLoading ? "Creating..." : "Create Book"}
            </Button>
          </form>
        </Card>

        <Card className="space-y-3">
          <div className="flex items-center justify-between">
            <h3 className="text-lg font-semibold">Books</h3>
            <Button variant="ghost" onClick={refresh} disabled={booksQuery.loading}>
              Refresh
            </Button>
          </div>
          {booksQuery.loading ? <LoadingState label="Loading books..." /> : null}
          {booksQuery.error ? <ErrorState message={booksQuery.error} /> : null}
          {deleteError ? <ErrorState message={deleteError} /> : null}

          {!booksQuery.loading && !booksQuery.error && !booksQuery.data?.length ? (
            <EmptyState title="No books yet" message="Create your first book in this world." />
          ) : null}

          <div className="space-y-2">
            {(booksQuery.data || []).map((book) => (
              <div
                key={book.id}
                className="flex items-start justify-between gap-3 rounded-md border border-border bg-surface px-3 py-3"
              >
                <div>
                  <p className="font-medium">{book.title}</p>
                  <p className="mt-1 text-sm text-muted">{book.summary || "No summary yet."}</p>
                </div>
                <div className="flex gap-2">
                  <Link to={`/worlds/${worldId}/books/${book.id}`}>
                    <Button variant="ghost">Open</Button>
                  </Link>
                  <Button
                    variant="ghost"
                    className="border-red-500/40 text-red-300 hover:bg-red-500/15"
                    onClick={() => {
                      setDeleteError(null);
                      setDeleteTarget(book);
                    }}
                  >
                    Delete
                  </Button>
                </div>
              </div>
            ))}
          </div>
        </Card>
      </div>

      <ConfirmDeleteModal
        open={Boolean(deleteTarget)}
        title="Delete Book"
        message={
          deleteTarget
            ? `Delete "${deleteTarget.title}" and all nested sections/subsections/entries?`
            : "Delete this book?"
        }
        loading={deleteLoading}
        onCancel={() => setDeleteTarget(null)}
        onConfirm={confirmDeleteBook}
      />
    </div>
  );
}

