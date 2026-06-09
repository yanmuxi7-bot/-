"use client";

import { Copy, Download } from "lucide-react";
import { useState } from "react";

import { Button } from "@/components/ui/button";
import { exportImageJson, exportImageMarkdown } from "@/lib/api";
import type { ImageAsset } from "@/lib/types";

export function ImageExportActions({ image }: { image: ImageAsset }) {
  const [status, setStatus] = useState<string>("");
  const markdownFilename = `${sanitizeFilename(image.filename)}-analysis.md`;
  const jsonFilename = `${sanitizeFilename(image.filename)}-analysis.json`;

  async function copyMarkdown() {
    try {
      const markdown = await exportImageMarkdown(image.id);
      await navigator.clipboard.writeText(markdown);
      setStatus("Markdown 已复制");
    } catch (error) {
      setStatus(error instanceof Error ? error.message : "复制失败");
    }
  }

  async function downloadMarkdown() {
    try {
      const markdown = await exportImageMarkdown(image.id);
      downloadText(markdownFilename, markdown, "text/markdown;charset=utf-8");
      setStatus("Markdown 已下载");
    } catch (error) {
      setStatus(error instanceof Error ? error.message : "下载失败");
    }
  }

  async function downloadJson() {
    try {
      const data = await exportImageJson(image.id);
      downloadText(jsonFilename, JSON.stringify(data, null, 2), "application/json;charset=utf-8");
      setStatus("JSON 已下载");
    } catch (error) {
      setStatus(error instanceof Error ? error.message : "下载失败");
    }
  }

  return (
    <div className="space-y-3">
      <div className="grid gap-2">
        <Button className="w-full" onClick={copyMarkdown} type="button" variant="outline">
          <Copy size={16} />
          复制 Markdown
        </Button>
        <Button className="w-full" onClick={downloadMarkdown} type="button" variant="outline">
          <Download size={16} />
          下载 Markdown
        </Button>
        <Button className="w-full" onClick={downloadJson} type="button" variant="outline">
          <Download size={16} />
          下载 JSON
        </Button>
      </div>
      {status ? <p className="text-xs text-muted-foreground">{status}</p> : null}
    </div>
  );
}

function downloadText(filename: string, content: string, type: string) {
  const blob = new Blob([content], { type });
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = filename;
  document.body.append(anchor);
  anchor.click();
  anchor.remove();
  URL.revokeObjectURL(url);
}

function sanitizeFilename(filename: string) {
  return filename.replace(/\.[^.]+$/, "").replace(/[\\/:*?"<>|]+/g, "-") || "image";
}
