import { useParams } from "react-router-dom";
import { PageHeader } from "../components/ui/PageHeader";
import { EntryEditorShell } from "../features/entry/EntryEditorShell";

export function EntryEditorPage() {
  const { entryId } = useParams();

  return (
    <div className="space-y-6">
      <PageHeader
        title="Entry Editor"
        description={`Editing entry #${entryId} with markdown, preview, autosave, tags, and entity links.`}
      />

      <EntryEditorShell entryId={entryId} />
    </div>
  );
}
