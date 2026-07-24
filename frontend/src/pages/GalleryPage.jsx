import { useParams } from "react-router-dom";
import { ImageGallery } from "../components/core/ImageGallery";
import { PageHeader } from "../components/ui/PageHeader";
import { UploadDropzone } from "../features/gallery/UploadDropzone";

export function GalleryPage() {
  const { worldId } = useParams();

  return (
    <div className="space-y-6">
      <PageHeader
        title="Gallery"
        description="Sketches, paintings, and references connected to your world."
      />

      <UploadDropzone worldId={worldId} autoUpload />

      <ImageGallery worldId={worldId} />
    </div>
  );
}
