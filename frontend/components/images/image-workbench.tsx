"use client";

import Link from "next/link";
import { ArrowLeft, FileText, Heart, ImageIcon, Sparkles, TagIcon, X } from "lucide-react";
import { useState } from "react";

import {
  addImageTagAction,
  generatePromptsAction,
  removeImageTagAction,
  runAnalysisAction,
  runOcrAction,
  suggestImageTagsAction,
  toggleImageFavoriteAction,
  updateImageStatusAction,
} from "@/app/actions";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { ImageExportActions } from "@/components/images/image-export-actions";
import { Input } from "@/components/ui/input";
import type { ImageAsset, PromptType, ReviewStatus } from "@/lib/types";
import { formatDateTime } from "@/lib/utils";

const promptTypeLabels: Record<PromptType, string> = {
  text_to_image_prompt: "图生图 Prompt",
  video_prompt: "视频 Prompt",
  creative_brief: "创意简报",
};

const reviewStatusLabels: Record<ReviewStatus, string> = {
  pending: "待处理",
  analyzed: "已分析",
  adopted: "已采用",
  launched: "已上线",
  discarded: "已废弃",
};

export function ImageWorkbench({ image }: { image: ImageAsset }) {
  const [failed, setFailed] = useState(false);
  const projectId = image.project_id;
  const ocrAction = runOcrAction.bind(null, projectId, image.id);
  const analysisAction = runAnalysisAction.bind(null, projectId, image.id);
  const promptsAction = generatePromptsAction.bind(null, projectId, image.id);
  const addTagAction = addImageTagAction.bind(null, projectId, image.id);
  const suggestTagsAction = suggestImageTagsAction.bind(null, projectId, image.id);
  const sizeLabel =
    image.width && image.height ? `${image.width} x ${image.height}` : "尺寸未记录";
  const fileSizeLabel =
    image.size_bytes > 0 ? `${Math.round(image.size_bytes / 1024)} KB` : "URL 记录";

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div className="min-w-0">
          <Link
            className="inline-flex items-center gap-2 text-sm text-muted-foreground hover:text-primary"
            href={`/projects/${projectId}`}
          >
            <ArrowLeft size={16} />
            返回项目
          </Link>
          <h1 className="mt-3 truncate text-2xl font-semibold">{image.filename}</h1>
          <p className="mt-2 text-sm text-muted-foreground">
            {sizeLabel} · {fileSizeLabel} · {image.mime_type}
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <form action={ocrAction}>
            <Button type="submit" variant="outline">
              <FileText size={16} />
              提取文案
            </Button>
          </form>
          <form action={analysisAction}>
            <Button type="submit" variant="secondary">
              <Sparkles size={16} />
              AI拆解
            </Button>
          </form>
          <form action={promptsAction}>
            <Button type="submit" variant="outline">
              <FileText size={16} />
              生成Prompt
            </Button>
          </form>
          <form action={suggestTagsAction}>
            <Button type="submit" variant="outline">
              <TagIcon size={16} />
              推荐标签
            </Button>
          </form>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-[minmax(0,1.1fr)_420px]">
        <section className="space-y-6">
          <Card className="overflow-hidden">
            <div className="flex aspect-[4/3] items-center justify-center bg-muted">
              {failed ? (
                <div className="flex flex-col items-center gap-2 text-sm text-muted-foreground">
                  <ImageIcon size={28} />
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
          </Card>
          <AnalysisPanel image={image} />
          <PromptPanel image={image} />
        </section>

        <aside className="space-y-6">
          <InfoPanel image={image} sizeLabel={sizeLabel} fileSizeLabel={fileSizeLabel} />
          <StatusPanel image={image} projectId={projectId} />
          <ExportPanel image={image} />
          <TagPanel image={image} projectId={projectId} addTagAction={addTagAction} />
          <OCRPanel image={image} />
        </aside>
      </div>
    </div>
  );
}

function StatusPanel({ image, projectId }: { image: ImageAsset; projectId: string }) {
  const statusAction = updateImageStatusAction.bind(null, projectId, image.id);
  const favoriteAction = toggleImageFavoriteAction.bind(null, projectId, image.id, !image.favorite);

  return (
    <Card>
      <CardHeader>
        <CardTitle>状态管理</CardTitle>
      </CardHeader>
      <CardContent className="space-y-3">
        <form action={statusAction} className="space-y-2">
          <label className="text-sm font-medium" htmlFor="review-status">
            业务状态
          </label>
          <div className="flex gap-2">
            <select
              className="h-10 w-full rounded-md border border-border bg-white px-3 text-sm outline-none transition-colors focus:border-primary focus:ring-2 focus:ring-primary/15"
              defaultValue={image.review_status}
              id="review-status"
              name="review_status"
            >
              {Object.entries(reviewStatusLabels).map(([value, label]) => (
                <option key={value} value={value}>
                  {label}
                </option>
              ))}
            </select>
            <Button className="shrink-0" type="submit" variant="outline">
              保存
            </Button>
          </div>
        </form>
        <form action={favoriteAction}>
          <Button className="w-full" type="submit" variant={image.favorite ? "secondary" : "outline"}>
            <Heart size={16} />
            {image.favorite ? "取消收藏" : "收藏素材"}
          </Button>
        </form>
      </CardContent>
    </Card>
  );
}

function ExportPanel({ image }: { image: ImageAsset }) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>导出</CardTitle>
      </CardHeader>
      <CardContent>
        <ImageExportActions image={image} />
      </CardContent>
    </Card>
  );
}

function InfoPanel({
  image,
  sizeLabel,
  fileSizeLabel,
}: {
  image: ImageAsset;
  sizeLabel: string;
  fileSizeLabel: string;
}) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>基础信息</CardTitle>
      </CardHeader>
      <CardContent className="space-y-3 text-sm">
        <InfoRow label="文件名" value={image.filename} />
        <InfoRow label="尺寸" value={sizeLabel} />
        <InfoRow label="大小" value={fileSizeLabel} />
        <InfoRow label="MIME" value={image.mime_type} />
        <InfoRow label="上传时间" value={formatDateTime(image.created_at)} />
      </CardContent>
    </Card>
  );
}

function InfoRow({ label, value }: { label: string; value: string }) {
  return (
    <div className="grid grid-cols-[72px_1fr] gap-3">
      <div className="text-muted-foreground">{label}</div>
      <div className="min-w-0 break-words text-foreground">{value}</div>
    </div>
  );
}

function TagPanel({
  image,
  projectId,
  addTagAction,
}: {
  image: ImageAsset;
  projectId: string;
  addTagAction: (formData: FormData) => Promise<void>;
}) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>标签</CardTitle>
      </CardHeader>
      <CardContent className="space-y-3">
        {image.tags.length > 0 ? (
          <div className="flex flex-wrap gap-2">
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
                <form action={removeImageTagAction.bind(null, projectId, image.id, tag.id)}>
                  <button
                    aria-label={`移除标签 ${tag.name}`}
                    className="inline-flex h-4 w-4 items-center justify-center rounded text-muted-foreground hover:bg-muted hover:text-foreground"
                    type="submit"
                  >
                    <X size={12} />
                  </button>
                </form>
              </div>
            ))}
          </div>
        ) : (
          <p className="text-sm text-muted-foreground">未添加标签</p>
        )}
        <form action={addTagAction} className="flex gap-2">
          <Input name="name" placeholder="输入标签名" />
          <Button className="shrink-0" type="submit" variant="outline">
            添加
          </Button>
        </form>
      </CardContent>
    </Card>
  );
}

function OCRPanel({ image }: { image: ImageAsset }) {
  const ocrText =
    image.ocr?.status === "succeeded"
      ? image.ocr.text
      : image.ocr?.status === "failed"
        ? image.ocr.error_message || "文案提取失败"
        : "未提取文案";

  return (
    <Card>
      <CardHeader>
        <CardTitle>OCR 文案</CardTitle>
      </CardHeader>
      <CardContent>
        <p className="whitespace-pre-wrap text-sm text-muted-foreground">{ocrText}</p>
      </CardContent>
    </Card>
  );
}

function AnalysisPanel({ image }: { image: ImageAsset }) {
  const analysis = image.analysis;

  return (
    <Card>
      <CardHeader>
        <CardTitle>AI 拆解结果</CardTitle>
      </CardHeader>
      <CardContent>
        {analysis?.status === "succeeded" ? (
          <div className="space-y-4 text-sm text-muted-foreground">
            <p className="text-foreground">{analysis.summary}</p>
            {analysis.hook ? <AnalysisField label="Hook" value={analysis.hook} /> : null}
            <AnalysisList label="卖点" values={analysis.selling_points} />
            <AnalysisList label="痛点" values={analysis.pain_points} />
            {analysis.audience ? <AnalysisField label="受众" value={analysis.audience} /> : null}
            <AnalysisList label="视觉元素" values={analysis.visual_elements} />
            {analysis.copywriting ? <AnalysisField label="文案" value={analysis.copywriting} /> : null}
            {analysis.call_to_action ? <AnalysisField label="行动引导" value={analysis.call_to_action} /> : null}
          </div>
        ) : analysis?.status === "failed" ? (
          <p className="text-sm text-red-600">{analysis.error_message || "AI 拆解失败"}</p>
        ) : (
          <p className="text-sm text-muted-foreground">未进行 AI 拆解</p>
        )}
      </CardContent>
    </Card>
  );
}

function PromptPanel({ image }: { image: ImageAsset }) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Prompt 结果</CardTitle>
      </CardHeader>
      <CardContent>
        {image.prompts.length > 0 ? (
          <div className="space-y-4">
            {image.prompts.map((prompt) => (
              <div key={prompt.id} className="space-y-2">
                <div className="text-sm font-medium text-foreground">
                  {promptTypeLabels[prompt.prompt_type]}
                </div>
                <pre className="max-h-72 overflow-auto whitespace-pre-wrap rounded-md bg-muted p-3 text-xs leading-5 text-muted-foreground">
                  {prompt.content}
                </pre>
              </div>
            ))}
          </div>
        ) : (
          <p className="text-sm text-muted-foreground">未生成 Prompt</p>
        )}
      </CardContent>
    </Card>
  );
}

function AnalysisField({ label, value }: { label: string; value: string }) {
  return (
    <div>
      <span className="font-medium text-foreground">{label}：</span>
      <span>{value}</span>
    </div>
  );
}

function AnalysisList({ label, values }: { label: string; values: string[] }) {
  if (values.length === 0) {
    return null;
  }

  return (
    <div>
      <div className="mb-2 font-medium text-foreground">{label}</div>
      <div className="flex flex-wrap gap-2">
        {values.map((value) => (
          <span key={value} className="rounded-md bg-muted px-2 py-1 text-xs text-muted-foreground">
            {value}
          </span>
        ))}
      </div>
    </div>
  );
}
