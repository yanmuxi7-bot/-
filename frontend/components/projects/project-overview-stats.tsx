import type { ReactNode } from "react";
import Link from "next/link";
import { Heart, Tags } from "lucide-react";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { ProjectStats, ReviewStatus } from "@/lib/types";

const statusLabels: Record<ReviewStatus, string> = {
  pending: "待处理",
  analyzed: "已分析",
  adopted: "已采用",
  launched: "已上线",
  discarded: "已废弃",
};

const statusOrder: ReviewStatus[] = ["pending", "analyzed", "adopted", "launched", "discarded"];

export function ProjectOverviewStats({
  projectId,
  stats,
}: {
  projectId: string;
  stats: ProjectStats;
}) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>项目概览</CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-4">
          <StatBox label="总素材数" value={stats.total_images} />
          <StatLink
            href={`/projects/${projectId}?favorite=true`}
            icon={<Heart size={16} />}
            label="收藏数"
            value={stats.favorite_images}
          />
          <StatBox
            label="OCR 成功 / 失败 / 未处理"
            value={`${stats.ocr_counts.succeeded} / ${stats.ocr_counts.failed} / ${stats.ocr_counts.missing}`}
          />
          <StatBox
            label="AI 成功 / 失败 / 未处理"
            value={`${stats.analysis_counts.succeeded} / ${stats.analysis_counts.failed} / ${stats.analysis_counts.missing}`}
          />
        </div>

        <div className="grid gap-4 xl:grid-cols-[1.3fr_1fr_1fr]">
          <div>
            <div className="mb-2 text-sm font-medium">状态分布</div>
            <div className="flex flex-wrap gap-2">
              {statusOrder.map((status) => (
                <Link
                  className="rounded-md border border-border bg-white px-3 py-2 text-sm hover:bg-muted"
                  href={`/projects/${projectId}?status=${status}`}
                  key={status}
                >
                  <span className="text-muted-foreground">{statusLabels[status]}</span>
                  <span className="ml-2 font-semibold text-foreground">{stats.status_counts[status]}</span>
                </Link>
              ))}
            </div>
          </div>

          <div>
            <div className="mb-2 text-sm font-medium">产物覆盖</div>
            <div className="space-y-2 text-sm text-muted-foreground">
              <ProgressRow
                label="Prompt"
                value={`${stats.prompt_counts.has_prompts} 有 / ${stats.prompt_counts.missing} 无`}
              />
              <ProgressRow
                label="标签"
                value={`${stats.tag_counts.tagged} 已打 / ${stats.tag_counts.untagged} 未打`}
              />
            </div>
          </div>

          <div>
            <div className="mb-2 flex items-center gap-2 text-sm font-medium">
              <Tags size={16} />
              Top 标签
            </div>
            {stats.top_tags.length > 0 ? (
              <div className="flex flex-wrap gap-2">
                {stats.top_tags.map((tag) => (
                  <Link
                    className="rounded-md border border-border bg-white px-2 py-1 text-xs hover:bg-muted"
                    href={`/projects/${projectId}?tag=${encodeURIComponent(tag.name)}`}
                    key={tag.name}
                  >
                    {tag.name}
                    <span className="ml-1 text-muted-foreground">{tag.count}</span>
                  </Link>
                ))}
              </div>
            ) : (
              <p className="text-sm text-muted-foreground">暂无标签</p>
            )}
          </div>
        </div>
      </CardContent>
    </Card>
  );
}

function StatBox({ label, value }: { label: string; value: number | string }) {
  return (
    <div className="rounded-md border border-border bg-muted/30 p-3">
      <div className="text-xs text-muted-foreground">{label}</div>
      <div className="mt-2 text-xl font-semibold">{value}</div>
    </div>
  );
}

function StatLink({
  href,
  icon,
  label,
  value,
}: {
  href: string;
  icon: ReactNode;
  label: string;
  value: number;
}) {
  return (
    <Link className="block rounded-md border border-border bg-muted/30 p-3 hover:bg-muted" href={href}>
      <div className="flex items-center gap-2 text-xs text-muted-foreground">
        {icon}
        {label}
      </div>
      <div className="mt-2 text-xl font-semibold">{value}</div>
    </Link>
  );
}

function ProgressRow({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex items-center justify-between gap-3 rounded-md border border-border bg-muted/30 px-3 py-2">
      <span>{label}</span>
      <span className="font-medium text-foreground">{value}</span>
    </div>
  );
}
