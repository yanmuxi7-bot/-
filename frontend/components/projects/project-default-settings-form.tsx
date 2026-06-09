import { Settings } from "lucide-react";

import { updateProjectDefaultsAction } from "@/app/actions";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { Project } from "@/lib/types";

export function ProjectDefaultSettingsForm({ project }: { project: Project }) {
  const action = updateProjectDefaultsAction.bind(null, project.id);

  return (
    <Card>
      <CardHeader>
        <CardTitle>自动处理默认设置</CardTitle>
      </CardHeader>
      <CardContent>
        <form action={action} className="space-y-4">
          <div className="space-y-3">
            <label className="flex items-center gap-2 text-sm text-muted-foreground">
              <input
                className="h-4 w-4"
                defaultChecked={project.default_auto_ocr}
                name="default_auto_ocr"
                type="checkbox"
              />
              默认自动 OCR
            </label>
            <label className="flex items-center gap-2 text-sm text-muted-foreground">
              <input
                className="h-4 w-4"
                defaultChecked={project.default_auto_analyze}
                name="default_auto_analyze"
                type="checkbox"
              />
              默认自动 AI拆解
            </label>
            <label className="flex items-center gap-2 text-sm text-muted-foreground">
              <input
                className="h-4 w-4"
                defaultChecked={project.default_auto_prompt}
                name="default_auto_prompt"
                type="checkbox"
              />
              默认自动生成 Prompt
            </label>
            <label className="flex items-center gap-2 text-sm text-muted-foreground">
              <input
                className="h-4 w-4"
                defaultChecked={project.default_auto_tag}
                name="default_auto_tag"
                type="checkbox"
              />
              默认自动推荐标签
            </label>
          </div>
          <Button className="w-full" type="submit" variant="outline">
            <Settings size={16} />
            保存默认设置
          </Button>
        </form>
      </CardContent>
    </Card>
  );
}
