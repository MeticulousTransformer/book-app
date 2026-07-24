import { useRef, useState } from "react";
import { galleryApi } from "../../lib/api/galleryApi";
import { clsx } from "../../lib/utils/clsx";
import { Button } from "../ui/Button";
import { ErrorState } from "../ui/ErrorState";

const ACCEPTED_FILE_TYPES = ["image/jpeg", "image/png", "image/webp"];
const ACCEPTED_EXTENSIONS = [".jpg", ".jpeg", ".png", ".webp"];

function canAccept(file) {
  const extension = file.name.toLowerCase().slice(file.name.lastIndexOf("."));
  return ACCEPTED_FILE_TYPES.includes(file.type) || ACCEPTED_EXTENSIONS.includes(extension);
}

export function UploadDropzone({
  worldId,
  autoUpload = false,
  multiple = true,
  className,
  disabled = false,
  onFilesSelected,
  onUploaded,
  onUploadError,
  caption,
}) {
  const inputRef = useRef(null);
  const [isDragging, setIsDragging] = useState(false);
  const [queuedFiles, setQueuedFiles] = useState([]);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState(null);

  async function uploadSingle(file) {
    if (!worldId) {
      throw new Error("worldId is required for upload.");
    }
    const formData = new FormData();
    formData.append("file", file);
    formData.append("title", file.name.replace(/\.[^/.]+$/, ""));
    if (caption) {
      formData.append("caption", caption);
    }
    return galleryApi.upload(worldId, formData);
  }

  async function processFiles(fileList) {
    const selected = Array.from(fileList || []).filter(canAccept);
    if (!selected.length) {
      const nextError = "No valid image files selected. Allowed: jpg, jpeg, png, webp.";
      setError(nextError);
      onUploadError?.(nextError);
      return;
    }

    setError(null);
    setQueuedFiles((current) => [...current, ...selected]);
    onFilesSelected?.(selected);

    if (!autoUpload || disabled) {
      return;
    }

    setUploading(true);
    try {
      const uploaded = [];
      for (const file of selected) {
        const result = await uploadSingle(file);
        uploaded.push(result);
      }
      onUploaded?.(uploaded);
    } catch (requestError) {
      const nextError = requestError?.message || "Upload failed.";
      setError(nextError);
      onUploadError?.(nextError);
    } finally {
      setUploading(false);
    }
  }

  function openFileDialog() {
    if (!disabled) {
      inputRef.current?.click();
    }
  }

  return (
    <div className={clsx("space-y-4", className)}>
      <div
        role="button"
        tabIndex={0}
        onClick={openFileDialog}
        onKeyDown={(event) => {
          if (event.key === "Enter" || event.key === " ") {
            event.preventDefault();
            openFileDialog();
          }
        }}
        onDragEnter={(event) => {
          event.preventDefault();
          if (!disabled) setIsDragging(true);
        }}
        onDragOver={(event) => event.preventDefault()}
        onDragLeave={(event) => {
          event.preventDefault();
          setIsDragging(false);
        }}
        onDrop={(event) => {
          event.preventDefault();
          setIsDragging(false);
          if (!disabled && event.dataTransfer.files?.length) {
            processFiles(event.dataTransfer.files);
          }
        }}
        className={clsx(
          "rounded-xl border border-dashed p-8 text-center transition",
          isDragging ? "border-accent bg-accent/10" : "border-border bg-surface",
          disabled ? "cursor-not-allowed opacity-60" : "cursor-pointer hover:border-accent/70"
        )}
      >
        <p className="text-sm text-muted">
          Drag and drop sketches, paintings, or references
        </p>
        <p className="mt-1 text-xs text-muted">Supports: JPG, JPEG, PNG, WEBP</p>
        <Button variant="ghost" className="mt-4" disabled={disabled || uploading}>
          {uploading ? "Uploading..." : "Browse Files"}
        </Button>
        <input
          ref={inputRef}
          type="file"
          multiple={multiple}
          accept={ACCEPTED_EXTENSIONS.join(",")}
          className="hidden"
          onChange={(event) => processFiles(event.target.files)}
        />
      </div>

      {error ? <ErrorState message={error} /> : null}

      {!!queuedFiles.length && (
        <ul className="rounded-lg border border-border bg-surface p-3 text-sm text-muted">
          {queuedFiles.map((file, index) => (
            <li key={`${file.name}-${file.size}-${index}`}>{file.name}</li>
          ))}
        </ul>
      )}
    </div>
  );
}
