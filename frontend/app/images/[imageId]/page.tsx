import { ImageWorkbench } from "@/components/images/image-workbench";
import { getImage } from "@/lib/api";

type ImageDetailPageProps = {
  params: Promise<{
    imageId: string;
  }>;
};

export default async function ImageDetailPage({ params }: ImageDetailPageProps) {
  const { imageId } = await params;
  const image = await getImage(imageId);

  return <ImageWorkbench image={image} />;
}
