import Link from "next/link";
import { Search, X } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import type { ReviewStatus } from "@/lib/types";

const reviewStatusOptions: Array<{ value: ReviewStatus; label: string }> = [
  { value: "pending", label: "待处理" },
  { value: "analyzed", label: "已分析" },
  { value: "adopted", label: "已采用" },
  { value: "launched", label: "已上线" },
  { value: "discarded", label: "已废弃" },
];

export function ImageSearchBar({
  projectId,
  query,
  tag,
  reviewStatus,
  favorite,
}: {
  projectId: string;
  query: string;
  tag: string;
  reviewStatus: ReviewStatus | "";
  favorite: "true" | "false" | "";
}) {
  const hasFilters = query.length > 0 || tag.length > 0 || reviewStatus.length > 0 || favorite.length > 0;

  return (
    <div className="rounded-md border border-border bg-white p-4">
      <form className="grid gap-3 md:grid-cols-[1fr_160px_160px_140px_auto]" method="get">
        <div className="relative">
          <Search className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-muted-foreground" size={16} />
          <Input
            className="pl-9"
            defaultValue={query}
            name="q"
            placeholder="搜索文件名、OCR、AI拆解、Prompt"
          />
        </div>
        <Input defaultValue={tag} name="tag" placeholder="标签筛选，如 SLG" />
        <select
          className="h-10 w-full rounded-md border border-border bg-white px-3 text-sm outline-none transition-colors focus:border-primary focus:ring-2 focus:ring-primary/15"
          defaultValue={reviewStatus}
          name="status"
        >
          <option value="">全部状态</option>
          {reviewStatusOptions.map((option) => (
            <option key={option.value} value={option.value}>
              {option.label}
            </option>
          ))}
        </select>
        <select
          className="h-10 w-full rounded-md border border-border bg-white px-3 text-sm outline-none transition-colors focus:border-primary focus:ring-2 focus:ring-primary/15"
          defaultValue={favorite}
          name="favorite"
        >
          <option value="">全部素材</option>
          <option value="true">只看收藏</option>
          <option value="false">未收藏</option>
        </select>
        <Button type="submit">
          <Search size={16} />
          搜索
        </Button>
      </form>
      {hasFilters ? (
        <div className="mt-3 flex flex-wrap items-center gap-2 text-sm text-muted-foreground">
          {query ? <span>关键词：{query}</span> : null}
          {tag ? <span>标签：{tag}</span> : null}
          {reviewStatus ? <span>状态：{reviewStatus}</span> : null}
          {favorite ? <span>{favorite === "true" ? "只看收藏" : "未收藏"}</span> : null}
          <Link
            className="inline-flex h-8 items-center gap-1 rounded-md border border-border bg-white px-3 text-xs font-medium text-foreground hover:bg-muted"
            href={`/projects/${projectId}`}
          >
            <X size={14} />
            清空筛选
          </Link>
        </div>
      ) : null}
    </div>
  );
}
