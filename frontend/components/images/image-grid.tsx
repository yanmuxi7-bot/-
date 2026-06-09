"use client";

import { useActionState, useEffect, useMemo, useState } from "react";
import { Loader2, WandSparkles } from "lucide-react";

import { processSelectedProjectImagesWithStateAction } from "@/app/actions";
import { ImageCard } from "@/components/images/image-card";
import { Button } from "@/components/ui/button";
import { ProcessResultSummary } from "@/components/projects/process-result-summary";
import type { ImageAsset, ProjectProcessResponse } from "@/lib/types";

export function ImageGrid({ images, projectId }: { images: ImageAsset[]; projectId: string }) {
  const imageIds = useMemo(() => images.map((image) => image.id), [images]);
  const [selectedIds, setSelectedIds] = useState<string[]>([]);

  useEffect(() => {
    setSelectedIds((current) => current.filter((imageId) => imageIds.includes(imageId)));
  }, [imageIds]);

  if (images.length === 0) {
    return (
      <div className="rounded-lg border border-dashed border-border bg-white p-8 text-center text-sm text-muted-foreground">
        这个项目还没有图片。
      </div>
    );
  }

  const selectedSet = new Set(selectedIds);
  const allSelected = selectedIds.length === imageIds.length && imageIds.length > 0;

  function toggleSelected(imageId: string, selected: boolean) {
    setSelectedIds((current) => {
      if (selected) {
        return current.includes(imageId) ? current : [...current, imageId];
      }
      return current.filter((currentId) => currentId !== imageId);
    });
  }

  return (
    <div className="space-y-4">
      <SelectedImagesProcessPanel
        allSelected={allSelected}
        onClearSelection={() => setSelectedIds([])}
        onSelectAll={() => setSelectedIds(imageIds)}
        projectId={projectId}
        selectedIds={selectedIds}
      />
      <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-3">
        {images.map((image) => (
          <ImageCard
            key={image.id}
            image={image}
            onSelectedChange={toggleSelected}
            projectId={projectId}
            selected={selectedSet.has(image.id)}
          />
        ))}
      </div>
    </div>
  );
}

function SelectedImagesProcessPanel({
  allSelected,
  onClearSelection,
  onSelectAll,
  projectId,
  selectedIds,
}: {
  allSelected: boolean;
  onClearSelection: () => void;
  onSelectAll: () => void;
  projectId: string;
  selectedIds: string[];
}) {
  const action = processSelectedProjectImagesWithStateAction.bind(null, projectId);
  const [result, formAction, isPending] = useActionState<ProjectProcessResponse | null, FormData>(
    action,
    null,
  );

  return (
    <div className="rounded-md border border-border bg-white p-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <div className="text-sm font-medium">处理已选素材</div>
          <div className="mt-1 text-xs text-muted-foreground">已选 {selectedIds.length} 张</div>
        </div>
        <div className="flex flex-wrap gap-2">
          <Button disabled={allSelected} onClick={onSelectAll} type="button" variant="outline">
            全选当前列表
          </Button>
          <Button disabled={selectedIds.length === 0} onClick={onClearSelection} type="button" variant="ghost">
            清空选择
          </Button>
        </div>
      </div>

      <form action={formAction} className="mt-4 space-y-4">
        {selectedIds.map((imageId) => (
          <input key={imageId} name="image_ids" type="hidden" value={imageId} />
        ))}
        <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-5">
          <label className="flex items-center gap-2 text-sm text-muted-foreground">
            <input className="h-4 w-4" defaultChecked name="run_ocr" type="checkbox" />
            OCR
          </label>
          <label className="flex items-center gap-2 text-sm text-muted-foreground">
            <input className="h-4 w-4" defaultChecked name="run_analyze" type="checkbox" />
            AI拆解
          </label>
          <label className="flex items-center gap-2 text-sm text-muted-foreground">
            <input className="h-4 w-4" defaultChecked name="run_prompt" type="checkbox" />
            Prompt
          </label>
          <label className="flex items-center gap-2 text-sm text-muted-foreground">
            <input className="h-4 w-4" defaultChecked name="run_tag" type="checkbox" />
            推荐标签
          </label>
          <label className="flex items-center gap-2 text-sm text-muted-foreground">
            <input className="h-4 w-4" defaultChecked name="only_missing" type="checkbox" />
            只处理缺失项
          </label>
        </div>
        <Button disabled={selectedIds.length === 0 || isPending} type="submit">
          {isPending ? <Loader2 className="animate-spin" size={16} /> : <WandSparkles size={16} />}
          {isPending ? "处理中" : "处理已选素材"}
        </Button>
      </form>

      {result ? <ProcessResultSummary result={result} /> : null}
    </div>
  );
}
