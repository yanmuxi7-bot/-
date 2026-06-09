import type { ProjectProcessResponse, ProjectProcessStepStats } from "@/lib/types";

export function ProcessResultSummary({ result }: { result: ProjectProcessResponse }) {
  return (
    <div className="mt-4 space-y-3 rounded-md border border-border bg-muted/30 p-3">
      <div>
        <div className="text-sm font-medium">本次处理结果</div>
        <div className="mt-1 text-xs text-muted-foreground">
          候选 {result.total_candidates} 张，已处理 {result.processed} 张
        </div>
      </div>
      <div className="grid gap-2 text-xs text-muted-foreground">
        <StepSummary label="OCR" stats={result.ocr} />
        <StepSummary label="AI拆解" stats={result.analysis} />
        <StepSummary label="Prompt" stats={result.prompts} />
        <StepSummary label="标签" stats={result.tags} />
      </div>
      {result.errors.length > 0 ? (
        <div className="space-y-1 text-xs text-destructive">
          {result.errors.slice(0, 3).map((error) => (
            <div key={`${error.image_id}-${error.step}-${error.message}`}>
              {error.step}: {error.message}
            </div>
          ))}
          {result.errors.length > 3 ? <div>还有 {result.errors.length - 3} 条错误</div> : null}
        </div>
      ) : null}
    </div>
  );
}

function StepSummary({ label, stats }: { label: string; stats: ProjectProcessStepStats }) {
  return (
    <div className="flex items-center justify-between gap-3 rounded-md border border-border bg-white px-3 py-2">
      <span>{label}</span>
      <span>
        成功 {stats.succeeded} / 失败 {stats.failed} / 跳过 {stats.skipped}
      </span>
    </div>
  );
}
