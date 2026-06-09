import { Upload } from "lucide-react";

import { uploadImageAction } from "@/app/actions";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";

type UploadDefaults = {
  autoOcr: boolean;
  autoAnalyze: boolean;
  autoPrompt: boolean;
  autoTag: boolean;
};

export function UploadImageForm({
  projectId,
  defaults,
}: {
  projectId: string;
  defaults: UploadDefaults;
}) {
  const action = uploadImageAction.bind(null, projectId);

  return (
    <Card>
      <CardHeader>
        <CardTitle>上传本地图片</CardTitle>
      </CardHeader>
      <CardContent>
        <form action={action} className="space-y-4">
          <div className="space-y-2">
            <label className="text-sm font-medium" htmlFor="upload-file">
              图片文件
            </label>
            <Input
              accept=".jpg,.jpeg,.png,.webp,image/jpeg,image/png,image/webp"
              id="upload-file"
              name="file"
              required
              type="file"
            />
          </div>
          <div className="space-y-2">
            <label className="text-sm font-medium" htmlFor="upload-filename">
              文件名，可选
            </label>
            <Input id="upload-filename" maxLength={255} name="filename" placeholder="不填则使用原始文件名" />
          </div>
          <div className="space-y-3 rounded-md border border-border bg-muted/40 p-3">
            <div className="text-sm font-medium">上传后自动处理</div>
            <label className="flex items-center gap-2 text-sm text-muted-foreground">
              <input className="h-4 w-4" defaultChecked={defaults.autoOcr} name="auto_ocr" type="checkbox" />
              上传后自动提取文案
            </label>
            <label className="flex items-center gap-2 text-sm text-muted-foreground">
              <input
                className="h-4 w-4"
                defaultChecked={defaults.autoAnalyze}
                name="auto_analyze"
                type="checkbox"
              />
              上传后自动 AI拆解
            </label>
            <label className="flex items-center gap-2 text-sm text-muted-foreground">
              <input
                className="h-4 w-4"
                defaultChecked={defaults.autoPrompt}
                name="auto_prompt"
                type="checkbox"
              />
              上传后自动生成 Prompt
            </label>
            <label className="flex items-center gap-2 text-sm text-muted-foreground">
              <input className="h-4 w-4" defaultChecked={defaults.autoTag} name="auto_tag" type="checkbox" />
              上传后自动推荐标签
            </label>
          </div>
          <Button className="w-full" type="submit">
            <Upload size={16} />
            上传图片
          </Button>
        </form>
      </CardContent>
    </Card>
  );
}
