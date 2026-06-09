import type {
  AnalysisResult,
  ImageAsset,
  ImageExportJson,
  ImageListResponse,
  OCRResult,
  PromptListResponse,
  Project,
  ProjectListResponse,
  ProjectProcessRequest,
  ProjectProcessResponse,
  ProjectProcessSelectedRequest,
  ProjectStats,
  ReviewStatus,
  Tag,
  TagListResponse,
} from "@/lib/types";

const API_BASE_URL =
  process.env.API_BASE_URL || process.env.NEXT_PUBLIC_API_BASE_URL || "http://127.0.0.1:8000";

async function apiFetch<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers || {}),
    },
    cache: "no-store",
  });

  if (!response.ok) {
    const message = await response.text();
    throw new Error(message || `Request failed with status ${response.status}`);
  }

  if (response.status === 204) {
    return undefined as T;
  }

  return response.json() as Promise<T>;
}

async function apiFormFetch<T>(path: string, body: FormData): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    method: "POST",
    body,
    cache: "no-store",
  });

  if (!response.ok) {
    const message = await response.text();
    throw new Error(message || `Request failed with status ${response.status}`);
  }

  return response.json() as Promise<T>;
}

async function apiTextFetch(path: string): Promise<string> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    cache: "no-store",
  });

  if (!response.ok) {
    const message = await response.text();
    throw new Error(message || `Request failed with status ${response.status}`);
  }

  return response.text();
}

export function listProjects() {
  return apiFetch<ProjectListResponse>("/projects");
}

export function getProject(projectId: string) {
  return apiFetch<Project>(`/projects/${projectId}`);
}

export function getProjectStats(projectId: string) {
  return apiFetch<ProjectStats>(`/projects/${projectId}/stats`);
}

export function createProject(payload: { name: string; description?: string }) {
  return apiFetch<Project>("/projects", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function updateProject(
  projectId: string,
  payload: {
    name?: string;
    description?: string | null;
    default_auto_ocr?: boolean;
    default_auto_analyze?: boolean;
    default_auto_prompt?: boolean;
    default_auto_tag?: boolean;
  },
) {
  return apiFetch<Project>(`/projects/${projectId}`, {
    method: "PATCH",
    body: JSON.stringify(payload),
  });
}

export function processProjectImages(projectId: string, payload: ProjectProcessRequest) {
  return apiFetch<ProjectProcessResponse>(`/projects/${projectId}/process`, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function processSelectedProjectImages(projectId: string, payload: ProjectProcessSelectedRequest) {
  return apiFetch<ProjectProcessResponse>(`/projects/${projectId}/process-selected`, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function listProjectImages(projectId: string) {
  return apiFetch<ImageListResponse>(`/projects/${projectId}/images`);
}

export function searchImages(params: {
  projectId?: string;
  tag?: string;
  filename?: string;
  text?: string;
  reviewStatus?: ReviewStatus;
  favorite?: boolean;
  limit?: number;
  offset?: number;
}) {
  const query = new URLSearchParams();
  if (params.projectId) {
    query.set("project_id", params.projectId);
  }
  if (params.tag) {
    query.set("tag", params.tag);
  }
  if (params.filename) {
    query.set("filename", params.filename);
  }
  if (params.text) {
    query.set("text", params.text);
  }
  if (params.reviewStatus) {
    query.set("review_status", params.reviewStatus);
  }
  if (typeof params.favorite === "boolean") {
    query.set("favorite", String(params.favorite));
  }
  if (typeof params.limit === "number") {
    query.set("limit", String(params.limit));
  }
  if (typeof params.offset === "number") {
    query.set("offset", String(params.offset));
  }
  return apiFetch<ImageListResponse>(`/images/search?${query.toString()}`);
}

export function getImage(imageId: string) {
  return apiFetch<ImageAsset>(`/images/${imageId}`);
}

export function updateImage(
  imageId: string,
  payload: {
    review_status?: ReviewStatus;
    favorite?: boolean;
  },
) {
  return apiFetch<ImageAsset>(`/images/${imageId}`, {
    method: "PATCH",
    body: JSON.stringify(payload),
  });
}

export function exportImageMarkdown(imageId: string) {
  return apiTextFetch(`/images/${imageId}/export?format=markdown`);
}

export function exportImageJson(imageId: string) {
  return apiFetch<ImageExportJson>(`/images/${imageId}/export?format=json`);
}

export function createProjectImage(
  projectId: string,
  payload: {
    filename: string;
    url: string;
    width?: number;
    height?: number;
  },
) {
  return apiFetch<ImageAsset>(`/projects/${projectId}/images`, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function uploadProjectImage(
  projectId: string,
  payload: {
    file: File;
    filename?: string;
    autoOcr?: boolean;
    autoAnalyze?: boolean;
    autoPrompt?: boolean;
    autoTag?: boolean;
  },
) {
  const formData = new FormData();
  formData.append("file", payload.file);
  if (payload.filename) {
    formData.append("filename", payload.filename);
  }
  if (typeof payload.autoOcr === "boolean") {
    formData.append("auto_ocr", String(payload.autoOcr));
  }
  if (typeof payload.autoAnalyze === "boolean") {
    formData.append("auto_analyze", String(payload.autoAnalyze));
  }
  if (typeof payload.autoPrompt === "boolean") {
    formData.append("auto_prompt", String(payload.autoPrompt));
  }
  if (typeof payload.autoTag === "boolean") {
    formData.append("auto_tag", String(payload.autoTag));
  }

  return apiFormFetch<ImageAsset>(`/projects/${projectId}/images/upload`, formData);
}

export function runImageOcr(imageId: string) {
  return apiFetch<OCRResult>(`/images/${imageId}/ocr`, {
    method: "POST",
  });
}

export function getImageOcr(imageId: string) {
  return apiFetch<OCRResult>(`/images/${imageId}/ocr`);
}

export function runImageAnalysis(imageId: string) {
  return apiFetch<AnalysisResult>(`/images/${imageId}/analyze`, {
    method: "POST",
  });
}

export function getImageAnalysis(imageId: string) {
  return apiFetch<AnalysisResult>(`/images/${imageId}/analysis`);
}

export function generateImagePrompts(imageId: string) {
  return apiFetch<PromptListResponse>(`/images/${imageId}/prompts`, {
    method: "POST",
  });
}

export function listImagePrompts(imageId: string) {
  return apiFetch<PromptListResponse>(`/images/${imageId}/prompts`);
}

export function createTag(payload: { name: string; category?: string; color?: string }) {
  return apiFetch<Tag>("/tags", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function listTags() {
  return apiFetch<TagListResponse>("/tags");
}

export function addImageTag(
  imageId: string,
  payload: {
    name: string;
    category?: string;
    color?: string;
  },
) {
  return apiFetch<Tag>(`/images/${imageId}/tags`, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function listImageTags(imageId: string) {
  return apiFetch<TagListResponse>(`/images/${imageId}/tags`);
}

export function removeImageTag(imageId: string, tagId: string) {
  return apiFetch<void>(`/images/${imageId}/tags/${tagId}`, {
    method: "DELETE",
  });
}

export function suggestImageTags(imageId: string) {
  return apiFetch<TagListResponse>(`/images/${imageId}/tags/suggest`, {
    method: "POST",
  });
}
