import { useMemo, useState } from "react";
import { galleryApi } from "../../lib/api/galleryApi";
import { useAsyncData } from "../../hooks/useAsyncData";
import { Button } from "../ui/Button";
import { Card } from "../ui/Card";
import { EmptyState } from "../ui/EmptyState";
import { ErrorState } from "../ui/ErrorState";
import { LoadingState } from "../ui/LoadingState";
import { ConfirmDeleteModal } from "./ConfirmDeleteModal";
import { clsx } from "../../lib/utils/clsx";

export function ImageGallery({
  worldId,
  filters,
  className,
  selectable = false,
  selectedIds = [],
  allowDelete = false,
  onSelect,
  onDeleteSuccess,
}) {
  const [refreshToken, setRefreshToken] = useState(0);
  const [pendingDeleteId, setPendingDeleteId] = useState(null);
  const [isDeleting, setIsDeleting] = useState(false);

  const filterKey = useMemo(() => JSON.stringify(filters || {}), [filters]);
  const { data, loading, error } = useAsyncData(
    () => galleryApi.listByWorld(worldId, filters),
    [worldId, filterKey, refreshToken]
  );

  async function confirmDelete() {
    if (!pendingDeleteId) return;
    setIsDeleting(true);
    try {
      await galleryApi.remove(pendingDeleteId, true);
      setPendingDeleteId(null);
      setRefreshToken((current) => current + 1);
      onDeleteSuccess?.(pendingDeleteId);
    } finally {
      setIsDeleting(false);
    }
  }

  if (loading) {
    return <LoadingState label="Loading gallery..." />;
  }

  if (error) {
    return <ErrorState message={error} />;
  }

  const images = data || [];
  if (!images.length) {
    return (
      <EmptyState
        title="No images yet"
        message="Upload sketches, paintings, or references to populate this gallery."
      />
    );
  }

  return (
    <>
      <div className={clsx("grid gap-3 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4", className)}>
        {images.map((image) => {
          const selected = selectedIds.includes(image.id);
          return (
            <Card
              key={image.id}
              className={clsx(
                "overflow-hidden p-0",
                selectable ? "cursor-pointer transition hover:border-accent" : "",
                selected ? "border-accent" : ""
              )}
              onClick={selectable ? () => onSelect?.(image) : undefined}
            >
              <img src={image.url} alt={image.title} className="h-40 w-full object-cover" />
              <div className="space-y-2 p-3">
                <p className="truncate text-sm font-medium">{image.title}</p>
                <p className="text-xs text-muted">{Math.round((image.size_bytes || 0) / 1024)} KB</p>
                {allowDelete ? (
                  <Button
                    variant="ghost"
                    className="w-full border-red-500/40 text-red-200 hover:bg-red-500/10"
                    onClick={(event) => {
                      event.stopPropagation();
                      setPendingDeleteId(image.id);
                    }}
                  >
                    Delete
                  </Button>
                ) : null}
              </div>
            </Card>
          );
        })}
      </div>

      <ConfirmDeleteModal
        open={Boolean(pendingDeleteId)}
        title="Delete Image"
        message="This will remove the image and its associations."
        loading={isDeleting}
        onCancel={() => setPendingDeleteId(null)}
        onConfirm={confirmDelete}
      />
    </>
  );
}
