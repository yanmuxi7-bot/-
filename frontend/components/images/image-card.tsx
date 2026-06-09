"use client";

import Link from "next/link";
import { ArrowRight, CheckSquare, FileText, ImageIcon, Sparkles, TagIcon } from "lucide-react";
import { useState } from "react";

import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import type { ImageAsset } from "@/lib/types";
import { formatDateTime } from "@/lib/utils";

export function ImageCard({
  image,
  onSelectedChange,
  projectId,
  selected = false,
}: {
  image: ImageAsset;
  onSelectedChange?: (imageId: string, selected: boolean) => void;
  projectId: string;
  selected?: boolean;
}) {
  const [failed, setFailed] = useState(false);
  const sizeLabel =
    image.width && image.height ? `${image.width} x ${image.height}` : "尺寸未记录";
  const fileSizeLabel =
    image.size_bytes > 0 ? `${Math.round(image.size_bytes / 1024)} KB` : "URL 记录";

  return (
    <Card className="overflow-hidden">
      {onSelectedChange ? (
        <label className="flex cursor-pointer items-center gap-2 border-b border-border bg-white px-4 py-3 text-sm font-medium">
          <input
            checked={selected}
            className="h-4 w-4"
            onChange={(event) => onSelectedChange(image.id, event.target.checked)}
            type="checkbox"
          />
          <CheckSquare size={16} />
          选择素材
        </label>
      ) : null}
      <div className="flex aspect-[4/3] items-center justify-center bg-muted">
        {failed ? (
          <div className="flex flex-col items-center gap-2 text-sm text-muted-foreground">
            <ImageIcon size={24} />
            <span>图片无法加载</span>
          </div>
        ) : (
          <img
            alt={image.filename}
            className="h-full w-full object-contain"
            onError={() => setFailed(true)}
            referrerPolicy="no-referrer"
            src={image.url}
          />
        )}
      </div>
      <CardContent className="space-y-3">
        <div className="flex items-start gap-3">
          <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-md bg-muted text-primary">
            <ImageIcon size={18} />
          </div>
          <div className="min-w-0">
            <h3 className="truncate text-sm font-semibold">{image.filename}</h3>
            <p className="mt-1 text-sm text-muted-foreground">{sizeLabel}</p>
            <p className="mt-1 text-xs text-muted-foreground">{fileSizeLabel}</p>
          </div>
        </div>
        <div className="text-xs text-muted-foreground">上传时间：{formatDateTime(image.created_at)}</div>
        <div className="rounded-md border border-border bg-muted/40 p-3">
          <div className="mb-2 flex items-center gap-2 text-sm font-medium">
            <TagIcon size={16} />
            素材标签
          </div>
          {image.tags.length > 0 ? (
            <div className="mb-3 flex flex-wrap gap-2">
              {image.tags.map((tag) => (
                <div
                  className="inline-flex max-w-full items-center gap-1 rounded-md border border-border bg-background px-2 py-1 text-xs text-foreground"
                  key={tag.id}
                  title={tag.category || undefined}
                >
                  <span
                    aria-hidden="true"
                    className="h-2 w-2 shrink-0 rounded-full"
                    style={{ backgroundColor: tag.color || "#64748b" }}
                  />
                  <Link
                    className="truncate hover:text-primary"
                    href={`/projects/${projectId}?tag=${encodeURIComponent(tag.name)}`}
                  >
                    {tag.name}
                  </Link>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-sm text-muted-foreground">未添加标签</p>
          )}
        </div>
        <div className="grid grid-cols-3 gap-2 text-xs text-muted-foreground">
          <div className="rounded-md border border-border bg-muted/30 p-2">
            <div className="mb-1 flex items-center gap-1 text-foreground">
              <FileText size={14} />
              OCR
            </div>
            {image.ocr?.status === "succeeded" ? "已提取" : image.ocr?.status === "failed" ? "失败" : "未提取"}
          </div>
          <div className="rounded-md border border-border bg-muted/30 p-2">
            <div className="mb-1 flex items-center gap-1 text-foreground">
              <Sparkles size={14} />
              拆解
            </div>
            {image.analysis?.status === "succeeded"
              ? "已完成"
              : image.analysis?.status === "failed"
                ? "失败"
                : "未拆解"}
          </div>
          <div className="rounded-md border border-border bg-muted/30 p-2">
            <div className="mb-1 flex items-center gap-1 text-foreground">
              <FileText size={14} />
              Prompt
            </div>
            {image.prompts.length > 0 ? `${image.prompts.length} 组` : "未生成"}
          </div>
        </div>
        <Link href={`/images/${image.id}`}>
          <Button className="w-full" variant="secondary">
            查看详情
            <ArrowRight size={16} />
          </Button>
        </Link>
      </CardContent>
    </Card>
  );
}
