import { Link } from "react-router-dom";
import { useState } from "react";
import { ConfirmDeleteModal } from "../components/core/ConfirmDeleteModal";
import { Button } from "../components/ui/Button";
import { Card } from "../components/ui/Card";
import { EmptyState } from "../components/ui/EmptyState";
import { ErrorState } from "../components/ui/ErrorState";
import { Input } from "../components/ui/Input";
import { LoadingState } from "../components/ui/LoadingState";
import { PageHeader } from "../components/ui/PageHeader";
import { useAsyncData } from "../hooks/useAsyncData";
import { worldsApi } from "../lib/api/worldsApi";

function normalizeText(value) {
  const trimmed = (value || "").trim();
  return trimmed ? trimmed : null;
}

export function HomePage() {
  const [refreshToken, setRefreshToken] = useState(0);
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [createLoading, setCreateLoading] = useState(false);
  const [createError, setCreateError] = useState(null);

  const [deleteTarget, setDeleteTarget] = useState(null);
  const [deleteLoading, setDeleteLoading] = useState(false);
  const [deleteError, setDeleteError] = useState(null);

  const worldsQuery = useAsyncData((signal) => worldsApi.list(undefined, { signal }), [refreshToken]);

  function refresh() {
    setRefreshToken((current) => current + 1);
  }

  async function submitWorld(event) {
    event.preventDefault();
    if (!name.trim()) {
      return;
    }
    setCreateLoading(true);
    setCreateError(null);
    try {
      await worldsApi.create({
        name: name.trim(),
        description: normalizeText(description),
      });
      setName("");
      setDescription("");
      refresh();
    } catch (error) {
      setCreateError(error?.message || "Could not create world.");
    } finally {
      setCreateLoading(false);
    }
  }

  async function confirmDeleteWorld() {
    if (!deleteTarget) {
      return;
    }
    setDeleteLoading(true);
    setDeleteError(null);
    try {
      await worldsApi.delete(deleteTarget.id, { force: true });
      setDeleteTarget(null);
      refresh();
    } catch (error) {
      setDeleteError(error?.message || "Could not delete world.");
    } finally {
      setDeleteLoading(false);
    }
  }

  return (
    <div className="space-y-6">
      <PageHeader
        title="Creative Workspace"
        description="Create your own worlds and start building books and chapters from scratch."
      />

      <div className="grid gap-6 xl:grid-cols-[1fr_2fr]">
        <Card>
          <form className="space-y-3" onSubmit={submitWorld}>
            <h3 className="text-lg font-semibold">Create World</h3>
            <Input
              value={name}
              onChange={(event) => setName(event.target.value)}
              placeholder="World name"
              required
            />
            <textarea
              value={description}
              onChange={(event) => setDescription(event.target.value)}
              placeholder="World description (optional)"
              className="min-h-[120px] w-full rounded-md border border-border bg-surface p-3 text-sm text-text outline-none transition focus:border-accent"
            />
            {createError ? <ErrorState message={createError} /> : null}
            <Button type="submit" disabled={createLoading || !name.trim()}>
              {createLoading ? "Creating..." : "Create World"}
            </Button>
          </form>
        </Card>

        <Card className="space-y-3">
          <div className="flex items-center justify-between">
            <h3 className="text-lg font-semibold">Your Worlds</h3>
            <Button variant="ghost" onClick={refresh} disabled={worldsQuery.loading}>
              Refresh
            </Button>
          </div>
          {worldsQuery.loading ? <LoadingState label="Loading worlds..." /> : null}
          {worldsQuery.error ? <ErrorState message={worldsQuery.error} /> : null}
          {deleteError ? <ErrorState message={deleteError} /> : null}

          {!worldsQuery.loading && !worldsQuery.error && !worldsQuery.data?.length ? (
            <EmptyState
              title="No worlds yet"
              message="Create your first world to start writing your own universe."
            />
          ) : null}

          <div className="space-y-2">
            {(worldsQuery.data || []).map((world) => (
              <div
                key={world.id}
                className="flex items-start justify-between gap-3 rounded-md border border-border bg-surface px-3 py-3"
              >
                <div>
                  <p className="font-medium">{world.name}</p>
                  <p className="mt-1 text-sm text-muted">{world.description || "No description yet."}</p>
                </div>
                <div className="flex gap-2">
                  <Link to={`/worlds/${world.id}`}>
                    <Button variant="ghost">Open</Button>
                  </Link>
                  <Button
                    variant="ghost"
                    className="border-red-500/40 text-red-300 hover:bg-red-500/15"
                    onClick={() => {
                      setDeleteError(null);
                      setDeleteTarget(world);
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
        title="Delete World"
        message={
          deleteTarget
            ? `Delete "${deleteTarget.name}" and all nested books, sections, entries, and entities?`
            : "Delete this world?"
        }
        loading={deleteLoading}
        onCancel={() => setDeleteTarget(null)}
        onConfirm={confirmDeleteWorld}
      />
    </div>
  );
}

