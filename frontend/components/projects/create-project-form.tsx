import { Plus } from "lucide-react";

import { createProjectAction } from "@/app/actions";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";

export function CreateProjectForm() {
  return (
    <Card>
      <CardHeader>
        <CardTitle>新建项目</CardTitle>
      </CardHeader>
      <CardContent>
        <form action={createProjectAction} className="space-y-4">
          <div className="space-y-2">
            <label className="text-sm font-medium" htmlFor="project-name">
              项目名称
            </label>
            <Input id="project-name" maxLength={120} name="name" required placeholder="例如：SLG 竞品素材拆解" />
          </div>
          <div className="space-y-2">
            <label className="text-sm font-medium" htmlFor="project-description">
              项目描述
            </label>
            <Textarea id="project-description" name="description" placeholder="记录投放方向、品类或参考素材来源" />
          </div>
          <Button className="w-full" type="submit">
            <Plus size={16} />
            创建项目
          </Button>
        </form>
      </CardContent>
    </Card>
  );
}
