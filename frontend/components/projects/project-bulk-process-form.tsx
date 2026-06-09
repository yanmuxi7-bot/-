"use client";

import { useActionState } from "react";
import { Loader2, WandSparkles } from "lucide-react";

import { processProjectImagesWithStateAction } from "@/app/actions";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { ProcessResultSummary } from "@/components/projects/process-result-summary";
import type { ProjectProcessResponse } from "@/lib/types";

export function ProjectBulkProcessForm({ projectId }: { projectId: string }) {
  const action = processProjectImagesWithStateAction.bind(null, projectId);
  const [result, formAction, isPending] = useActionState<ProjectProcessResponse | null, FormData>(
    action,
    null,
  );

  return (
    <Card>
      <CardHeader>
        <CardTitle>批量处理</CardTitle>
      </CardHeader>
      <CardContent>
        <form action={formAction} className="space-y-4">
          <ProcessOptions />

          <div className="grid gap-3">
            <div className="space-y-2">
              <label className="text-sm font-medium" htmlFor="bulk-review-status">
                状态筛选
              </label>
              <select
                className="h-10 w-full rounded-md border border-border bg-white px-3 text-sm outline-none transition-colors focus:border-primary focus:ring-2 focus:ring-primary/15"
                defaultValue=""
                id="bulk-review-status"
                name="review_status"
              >
                <option value="">全部状态</option>
                <option value="pending">待处理</option>
                <option value="analyzed">已分析</option>
                <option value="adopted">已采用</option>
                <option value="launched">已上线</option>
                <option value="discarded">已废弃</option>
              </select>
            </div>

            <div className="space-y-2">
              <label className="text-sm font-medium" htmlFor="bulk-favorite">
                收藏筛选
              </label>
              <select
                className="h-10 w-full rounded-md border border-border bg-white px-3 text-sm outline-none transition-colors focus:border-primary focus:ring-2 focus:ring-primary/15"
                defaultValue=""
                id="bulk-favorite"
                name="favorite"
              >
                <option value="">全部素材</option>
                <option value="true">只处理收藏</option>
                <option value="false">只处理未收藏</option>
              </select>
            </div>

            <div className="space-y-2">
              <label className="text-sm font-medium" htmlFor="bulk-limit">
                限制数量
              </label>
              <Input defaultValue={50} id="bulk-limit" max={200} min={1} name="limit" type="number" />
            </div>
          </div>

          <Button className="w-full" disabled={isPending} type="submit">
            {isPending ? <Loader2 className="animate-spin" size={16} /> : <WandSparkles size={16} />}
            {isPending ? "处理中" : "开始批量处理"}
          </Button>
        </form>

        {result ? <ProcessResultSummary result={result} /> : null}
      </CardContent>
    </Card>
  );
}

function ProcessOptions() {
  return (
    <div className="space-y-3">
      <label className="flex items-center gap-2 text-sm text-muted-foreground">
        <input className="h-4 w-4" defaultChecked name="run_ocr" type="checkbox" />
        批量 OCR
      </label>
      <label className="flex items-center gap-2 text-sm text-muted-foreground">
        <input className="h-4 w-4" defaultChecked name="run_analyze" type="checkbox" />
        批量 AI拆解
      </label>
      <label className="flex items-center gap-2 text-sm text-muted-foreground">
        <input className="h-4 w-4" defaultChecked name="run_prompt" type="checkbox" />
        批量生成 Prompt
      </label>
      <label className="flex items-center gap-2 text-sm text-muted-foreground">
        <input className="h-4 w-4" defaultChecked name="run_tag" type="checkbox" />
        批量推荐标签
      </label>
      <label className="flex items-center gap-2 text-sm text-muted-foreground">
        <input className="h-4 w-4" defaultChecked name="only_missing" type="checkbox" />
        只处理缺失项
      </label>
    </div>
  );
}
