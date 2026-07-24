import { useEffect, useMemo, useState } from "react";
import { Button } from "../ui/Button";
import { Card } from "../ui/Card";
import { ErrorState } from "../ui/ErrorState";
import { Input } from "../ui/Input";

function parseIds(value) {
  return value
    .split(",")
    .map((token) => token.trim())
    .filter(Boolean)
    .map((token) => Number(token))
    .filter((token) => Number.isInteger(token) && token > 0);
}

export function EntityForm({
  title = "Entity",
  initialValues,
  submitLabel = "Save",
  submitting = false,
  error = null,
  includeAssociationFields = true,
  onSubmit,
  onCancel,
}) {
  const resolvedInitialValues = useMemo(
    () => ({
      name: initialValues?.name || "",
      summary: initialValues?.summary || "",
      notes: initialValues?.notes || "",
      image_asset_ids: initialValues?.image_asset_ids || [],
      tag_ids: initialValues?.tag_ids || [],
    }),
    [initialValues]
  );

  const [form, setForm] = useState({
    name: resolvedInitialValues.name,
    summary: resolvedInitialValues.summary,
    notes: resolvedInitialValues.notes,
    imageAssetIds: resolvedInitialValues.image_asset_ids.join(", "),
    tagIds: resolvedInitialValues.tag_ids.join(", "),
  });

  useEffect(() => {
    setForm({
      name: resolvedInitialValues.name,
      summary: resolvedInitialValues.summary,
      notes: resolvedInitialValues.notes,
      imageAssetIds: resolvedInitialValues.image_asset_ids.join(", "),
      tagIds: resolvedInitialValues.tag_ids.join(", "),
    });
  }, [resolvedInitialValues]);

  function updateField(field, value) {
    setForm((current) => ({ ...current, [field]: value }));
  }

  function submit(event) {
    event.preventDefault();
    onSubmit?.({
      name: form.name.trim(),
      summary: form.summary.trim() || null,
      notes: form.notes.trim() || null,
      image_asset_ids: includeAssociationFields ? parseIds(form.imageAssetIds) : [],
      tag_ids: includeAssociationFields ? parseIds(form.tagIds) : [],
    });
  }

  return (
    <Card>
      <form onSubmit={submit} className="space-y-4">
        <div>
          <h3 className="text-lg font-semibold">{title}</h3>
          <p className="mt-1 text-sm text-muted">Create or edit world entities with clean structured data.</p>
        </div>

        <Input
          value={form.name}
          placeholder="Name"
          onChange={(event) => updateField("name", event.target.value)}
          required
        />

        <textarea
          value={form.summary}
          placeholder="Summary"
          onChange={(event) => updateField("summary", event.target.value)}
          className="min-h-[96px] w-full rounded-md border border-border bg-surface p-3 text-sm text-text outline-none transition focus:border-accent"
        />

        <textarea
          value={form.notes}
          placeholder="Notes"
          onChange={(event) => updateField("notes", event.target.value)}
          className="min-h-[140px] w-full rounded-md border border-border bg-surface p-3 text-sm text-text outline-none transition focus:border-accent"
        />

        {includeAssociationFields ? (
          <div className="grid gap-3 md:grid-cols-2">
            <Input
              value={form.imageAssetIds}
              placeholder="Image Asset IDs (e.g. 1,2,3)"
              onChange={(event) => updateField("imageAssetIds", event.target.value)}
            />
            <Input
              value={form.tagIds}
              placeholder="Tag IDs (e.g. 5,8)"
              onChange={(event) => updateField("tagIds", event.target.value)}
            />
          </div>
        ) : null}

        {error ? <ErrorState message={error} /> : null}

        <div className="flex justify-end gap-2">
          {onCancel ? (
            <Button type="button" variant="ghost" onClick={onCancel} disabled={submitting}>
              Cancel
            </Button>
          ) : null}
          <Button type="submit" disabled={submitting || !form.name.trim()}>
            {submitting ? "Saving..." : submitLabel}
          </Button>
        </div>
      </form>
    </Card>
  );
}
