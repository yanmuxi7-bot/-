import { FolderOpen } from "lucide-react";
import Link from "next/link";

import { Card, CardContent } from "@/components/ui/card";
import { formatDateTime } from "@/lib/utils";
import type { Project } from "@/lib/types";

export function ProjectCard({ project }: { project: Project }) {
  return (
    <Link href={`/projects/${project.id}`}>
      <Card className="h-full transition-colors hover:border-primary">
        <CardContent className="flex h-full flex-col gap-4">
          <div className="flex items-start gap-3">
            <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-md bg-muted text-primary">
              <FolderOpen size={20} />
            </div>
            <div className="min-w-0">
              <h3 className="truncate text-sm font-semibold">{project.name}</h3>
              <p className="mt-1 line-clamp-2 text-sm text-muted-foreground">
                {project.description || "暂无描述"}
              </p>
            </div>
          </div>
          <div className="mt-auto text-xs text-muted-foreground">
            创建时间：{formatDateTime(project.created_at)}
          </div>
        </CardContent>
      </Card>
    </Link>
  );
}
