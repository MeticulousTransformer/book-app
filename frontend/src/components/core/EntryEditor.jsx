import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { Button } from "../ui/Button";
import { Card } from "../ui/Card";
import { ErrorState } from "../ui/ErrorState";
import { Input } from "../ui/Input";
import { LoadingState } from "../ui/LoadingState";
import { clsx } from "../../lib/utils/clsx";

export function EntryEditor({
  title,
  content,
  selectedTagIds = [],
  availableTags = [],
  previewMode = false,
  onPreviewToggle,
  onTitleChange,
  onContentChange,
  onToggleTag,
  onSave,
  favoriteEnabled = false,
  favoriteValue = false,
  onToggleFavorite,
  saving = false,
  dirty = false,
  loadError = null,
  saveError = null,
  tagsError = null,
  tagsLoading = false,
  wordCount = 0,
  lastSavedAt = null,
  titlePlaceholder = "Entry title",
  contentPlaceholder = "Write your entry content...",
  className,
}) {
  function formatSaveState() {
    if (saving) {
      return "Saving...";
    }
    if (dirty) {
      return "Unsaved changes";
    }
    if (!lastSavedAt) {
      return "Saved";
    }
    const localTime = lastSavedAt.toLocaleTimeString([], {
      hour: "2-digit",
      minute: "2-digit",
    });
    return `Saved at ${localTime}`;
  }

  return (
    <Card className={clsx("space-y-4", className)}>
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-border pb-4">
        <div className="flex items-center gap-2">
          <Button
            variant={previewMode ? "ghost" : "primary"}
            onClick={() => onPreviewToggle?.(false)}
          >
            Write
          </Button>
          <Button
            variant={previewMode ? "primary" : "ghost"}
            onClick={() => onPreviewToggle?.(true)}
          >
            Preview
          </Button>
          {favoriteEnabled ? (
            <Button variant="ghost" onClick={onToggleFavorite}>
              {favoriteValue ? "Unfavorite" : "Favorite"}
            </Button>
          ) : null}
        </div>

        <div className="text-right">
          <p className="text-xs text-muted">{formatSaveState()}</p>
          <p className="text-xs text-muted">{wordCount} words</p>
        </div>
      </div>

      <div className="space-y-4">
        <Input
          value={title}
          placeholder={titlePlaceholder}
          onChange={(event) => onTitleChange?.(event.target.value)}
        />

        {previewMode ? (
          <div className="entry-markdown min-h-[420px] rounded-md border border-border bg-surface p-4">
            {content.trim() ? (
              <ReactMarkdown remarkPlugins={[remarkGfm]}>{content}</ReactMarkdown>
            ) : (
              <p className="text-sm text-muted">Nothing to preview yet.</p>
            )}
          </div>
        ) : (
          <textarea
            value={content}
            placeholder={contentPlaceholder}
            onChange={(event) => onContentChange?.(event.target.value)}
            className="min-h-[420px] w-full rounded-md border border-border bg-surface p-3 text-sm text-text outline-none transition focus:border-accent"
          />
        )}

        <div className="space-y-2">
          <p className="text-xs uppercase tracking-[0.12em] text-muted">Tags</p>
          {tagsLoading ? <LoadingState label="Loading tags..." /> : null}
          {availableTags.length ? (
            <div className="flex flex-wrap gap-2">
              {availableTags.map((tag) => {
                const active = selectedTagIds.includes(tag.id);
                return (
                  <button
                    key={tag.id}
                    type="button"
                    onClick={() => onToggleTag?.(tag.id)}
                    className={clsx(
                      "rounded-full border px-3 py-1 text-xs transition",
                      active
                        ? "border-accent bg-accent/15 text-text"
                        : "border-border bg-surface text-muted hover:border-accent/60 hover:text-text"
                    )}
                  >
                    {tag.name}
                  </button>
                );
              })}
            </div>
          ) : tagsLoading ? null : (
            <p className="text-sm text-muted">No tags available for this entry's world.</p>
          )}
          {tagsError ? <ErrorState message={tagsError} /> : null}
        </div>

        {loadError ? <ErrorState message={loadError} /> : null}
        {saveError ? <ErrorState message={saveError} /> : null}

        <div className="flex justify-end">
          <Button onClick={() => onSave?.()} disabled={saving || !title.trim()}>
            {saving ? "Saving..." : "Save Now"}
          </Button>
        </div>
      </div>
    </Card>
  );
}
