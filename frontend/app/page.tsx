import { CreateProjectForm } from "@/components/projects/create-project-form";
import { ProjectList } from "@/components/projects/project-list";
import { listProjects } from "@/lib/api";

export default async function ProjectsPage() {
  const projects = await listProjects();

  return (
    <div className="grid gap-6 lg:grid-cols-[360px_1fr]">
      <aside>
        <CreateProjectForm />
      </aside>
      <section className="space-y-4">
        <div className="flex items-end justify-between gap-4">
          <div>
            <h1 className="text-2xl font-semibold">项目列表</h1>
            <p className="mt-1 text-sm text-muted-foreground">共 {projects.total} 个项目</p>
          </div>
        </div>
        <ProjectList projects={projects.items} />
      </section>
    </div>
  );
}
