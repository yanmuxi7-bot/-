import { ImagePlus } from "lucide-react";

import { createImageAction } from "@/app/actions";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";

export function CreateImageForm({ projectId }: { projectId: string }) {
  const action = createImageAction.bind(null, projectId);

  return (
    <Card>
      <CardHeader>
        <CardTitle>添加图片记录</CardTitle>
      </CardHeader>
      <CardContent>
        <form action={action} className="grid gap-4 md:grid-cols-2">
          <div className="space-y-2 md:col-span-2">
            <label className="text-sm font-medium" htmlFor="image-url">
              图片 URL
            </label>
            <Input
              id="image-url"
              name="url"
              placeholder="https://example.com/test-image.png"
              required
              type="url"
            />
          </div>
          <div className="space-y-2 md:col-span-2">
            <label className="text-sm font-medium" htmlFor="image-filename">
              文件名
            </label>
            <Input id="image-filename" maxLength={255} name="filename" placeholder="test-image.png" required />
          </div>
          <div className="space-y-2">
            <label className="text-sm font-medium" htmlFor="image-width">
              宽度
            </label>
            <Input id="image-width" min={1} name="width" placeholder="1024" type="number" />
          </div>
          <div className="space-y-2">
            <label className="text-sm font-medium" htmlFor="image-height">
              高度
            </label>
            <Input id="image-height" min={1} name="height" placeholder="768" type="number" />
          </div>
          <Button className="md:col-span-2" type="submit">
            <ImagePlus size={16} />
            添加图片
          </Button>
        </form>
      </CardContent>
    </Card>
  );
}
