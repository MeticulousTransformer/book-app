import { EntryEditor } from "../../components/core/EntryEditor";
import { Card } from "../../components/ui/Card";
import { ErrorState } from "../../components/ui/ErrorState";
import { LoadingState } from "../../components/ui/LoadingState";
import { EntryRelationsPanel } from "./EntryRelationsPanel";
import { useEntryEditor } from "./useEntryEditor";

export function EntryEditorShell({ entryId }) {
  const editor = useEntryEditor(entryId);

  if (editor.loading) {
    return (
      <Card>
        <LoadingState label="Loading entry editor..." />
      </Card>
    );
  }

  if (editor.loadError && !editor.draft.title && !editor.draft.content) {
    return (
      <Card>
        <ErrorState message={editor.loadError} />
      </Card>
    );
  }

  return (
    <div className="grid gap-6 xl:grid-cols-[2fr_1fr]">
      <EntryEditor
        title={editor.draft.title}
        content={editor.draft.content}
        selectedTagIds={editor.draft.tag_ids}
        availableTags={editor.availableTags}
        previewMode={editor.previewMode}
        onPreviewToggle={editor.setPreviewMode}
        onTitleChange={editor.setTitle}
        onContentChange={editor.setContent}
        onToggleTag={editor.toggleTag}
        onSave={editor.saveNow}
        saving={editor.isSaving}
        dirty={editor.dirty}
        loadError={editor.loadError}
        saveError={editor.saveError}
        tagsError={editor.tagsError}
        tagsLoading={editor.tagsLoading}
        favoriteEnabled={editor.favoriteSupported}
        favoriteValue={editor.draft.favorite}
        onToggleFavorite={editor.toggleFavorite}
        wordCount={editor.wordCount}
        lastSavedAt={editor.lastSavedAt}
        contentPlaceholder="Start writing scene notes, dialogue, or world details here..."
      />

      <EntryRelationsPanel
        worldId={editor.worldId}
        loading={editor.loading}
        relationsLoading={editor.relationsLoading}
        relationsError={editor.relationsError}
        availableCharacters={editor.availableCharacters}
        availablePlaces={editor.availablePlaces}
        availableEvents={editor.availableEvents}
        linkedCharacterIds={editor.draft.character_ids}
        linkedPlaceIds={editor.draft.place_ids}
        linkedEventIds={editor.draft.event_ids}
        onToggleCharacter={editor.toggleCharacter}
        onTogglePlace={editor.togglePlace}
        onToggleEvent={editor.toggleEvent}
      />
    </div>
  );
}
