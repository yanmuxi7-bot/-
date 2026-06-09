import Link from "next/link";

import { CreateImageForm } from "@/components/images/create-image-form";
import { ImageGrid } from "@/components/images/image-grid";
import { ImageSearchBar } from "@/components/images/image-search-bar";
import { UploadImageForm } from "@/components/images/upload-image-form";
import { ProjectBulkProcessForm } from "@/components/projects/project-bulk-process-form";
import { ProjectDefaultSettingsForm } from "@/components/projects/project-default-settings-form";
import { ProjectOverviewStats } from "@/components/projects/project-overview-stats";
import { getProject, getProjectStats, listProjectImages, searchImages } from "@/lib/api";
import type { ReviewStatus } from "@/lib/types";
import { formatDateTime } from "@/lib/utils";

type ProjectDetailPageProps = {
  params: Promise<{
    projectId: string;
  }>;
  searchParams?: Promise<{
    q?: string;
    tag?: string;
    status?: string;
    favorite?: string;
  }>;
};

const reviewStatuses = new Set(["pending", "analyzed", "adopted", "launched", "discarded"]);

export default async function ProjectDetailPage({ params, searchParams }: ProjectDetailPageProps) {
  const { projectId } = await params;
  const filters = (await searchParams) || {};
  const query = (filters.q || "").trim();
  const tag = (filters.tag || "").trim();
  const reviewStatus = reviewStatuses.has(filters.status || "")
    ? (filters.status as ReviewStatus)
    : "";
  const favorite = filters.favorite === "true" || filters.favorite === "false" ? filters.favorite : "";
  const hasFilters = query.length > 0 || tag.length > 0 || reviewStatus.length > 0 || favorite.length > 0;
  const [project, stats, images] = await Promise.all([
    getProject(projectId),
    getProjectStats(projectId),
    hasFilters
      ? searchImages({
          projectId,
          text: query || undefined,
          tag: tag || undefined,
          reviewStatus: reviewStatus || undefined,
          favorite: favorite ? favorite === "true" : undefined,
        })
      : listProjectImages(projectId),
  ]);

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <Link className="text-sm text-muted-foreground hover:text-primary" href="/">
            返回项目列表
          </Link>
          <h1 className="mt-3 text-2xl font-semibold">{project.name}</h1>
          <p className="mt-2 max-w-3xl text-sm text-muted-foreground">
            {project.description || "暂无项目描述"}
          </p>
          <p className="mt-2 text-xs text-muted-foreground">创建时间：{formatDateTime(project.created_at)}</p>
        </div>
      </div>

      <ProjectOverviewStats projectId={project.id} stats={stats} />

      <div className="grid gap-6 lg:grid-cols-[360px_1fr]">
        <aside className="space-y-6">
          <ProjectDefaultSettingsForm project={project} />
          <ProjectBulkProcessForm projectId={project.id} />
          <UploadImageForm
            defaults={{
              autoOcr: project.default_auto_ocr,
              autoAnalyze: project.default_auto_analyze,
              autoPrompt: project.default_auto_prompt,
              autoTag: project.default_auto_tag,
            }}
            projectId={project.id}
          />
          <CreateImageForm projectId={project.id} />
        </aside>
        <section className="space-y-4">
          <div>
            <h2 className="text-lg font-semibold">{hasFilters ? "筛选结果" : "图片列表"}</h2>
            <p className="mt-1 text-sm text-muted-foreground">共 {images.total} 张图片</p>
          </div>
          <ImageSearchBar
            favorite={favorite}
            projectId={project.id}
            query={query}
            reviewStatus={reviewStatus}
            tag={tag}
          />
          <ImageGrid images={images.items} projectId={project.id} />
        </section>
      </div>
    </div>
  );
}
