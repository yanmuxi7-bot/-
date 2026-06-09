"use server";

import { revalidatePath } from "next/cache";
import { redirect } from "next/navigation";

import {
  addImageTag,
  createProject,
  createProjectImage,
  generateImagePrompts,
  processProjectImages,
  processSelectedProjectImages,
  removeImageTag,
  runImageAnalysis,
  runImageOcr,
  suggestImageTags,
  updateImage,
  updateProject,
  uploadProjectImage,
} from "@/lib/api";
import type { ProjectProcessResponse, ReviewStatus } from "@/lib/types";

function optionalString(value: FormDataEntryValue | null) {
  const text = typeof value === "string" ? value.trim() : "";
  return text.length > 0 ? text : undefined;
}

function optionalNumber(value: FormDataEntryValue | null) {
  const text = typeof value === "string" ? value.trim() : "";
  if (!text) {
    return undefined;
  }
  const number = Number(text);
  return Number.isFinite(number) ? number : undefined;
}

function optionalLimitedNumber(value: FormDataEntryValue | null, fallback: number) {
  const number = optionalNumber(value);
  if (typeof number !== "number") {
    return fallback;
  }
  return Math.max(1, Math.min(200, Math.trunc(number)));
}

function checkboxValue(value: FormDataEntryValue | null) {
  return value === "on" || value === "true" || value === "1";
}

const reviewStatuses = new Set(["pending", "analyzed", "adopted", "launched", "discarded"]);

function parseReviewStatus(value: FormDataEntryValue | null): ReviewStatus {
  const status = typeof value === "string" ? value : "";
  if (!reviewStatuses.has(status)) {
    throw new Error("Invalid review status");
  }
  return status as ReviewStatus;
}

function parseOptionalReviewStatus(value: FormDataEntryValue | null): ReviewStatus | null {
  const status = typeof value === "string" ? value : "";
  if (!status) {
    return null;
  }
  if (!reviewStatuses.has(status)) {
    throw new Error("Invalid review status");
  }
  return status as ReviewStatus;
}

function parseOptionalFavorite(value: FormDataEntryValue | null): boolean | null {
  if (value === "true") {
    return true;
  }
  if (value === "false") {
    return false;
  }
  return null;
}

export async function createProjectAction(formData: FormData) {
  const name = optionalString(formData.get("name"));
  if (!name) {
    throw new Error("Project name is required");
  }

  const project = await createProject({
    name,
    description: optionalString(formData.get("description")),
  });

  revalidatePath("/");
  redirect(`/projects/${project.id}`);
}

export async function createImageAction(projectId: string, formData: FormData) {
  const filename = optionalString(formData.get("filename"));
  const url = optionalString(formData.get("url"));

  if (!filename || !url) {
    throw new Error("Image filename and URL are required");
  }

  await createProjectImage(projectId, {
    filename,
    url,
    width: optionalNumber(formData.get("width")),
    height: optionalNumber(formData.get("height")),
  });

  revalidatePath(`/projects/${projectId}`);
}

export async function updateProjectDefaultsAction(projectId: string, formData: FormData) {
  await updateProject(projectId, {
    default_auto_ocr: checkboxValue(formData.get("default_auto_ocr")),
    default_auto_analyze: checkboxValue(formData.get("default_auto_analyze")),
    default_auto_prompt: checkboxValue(formData.get("default_auto_prompt")),
    default_auto_tag: checkboxValue(formData.get("default_auto_tag")),
  });

  revalidatePath("/");
  revalidatePath(`/projects/${projectId}`);
}

function buildProjectProcessPayload(formData: FormData) {
  return {
    run_ocr: checkboxValue(formData.get("run_ocr")),
    run_analyze: checkboxValue(formData.get("run_analyze")),
    run_prompt: checkboxValue(formData.get("run_prompt")),
    run_tag: checkboxValue(formData.get("run_tag")),
    only_missing: checkboxValue(formData.get("only_missing")),
    review_status: parseOptionalReviewStatus(formData.get("review_status")),
    favorite: parseOptionalFavorite(formData.get("favorite")),
    limit: optionalLimitedNumber(formData.get("limit"), 50),
  };
}

function buildSelectedProjectProcessPayload(formData: FormData) {
  const imageIds = formData
    .getAll("image_ids")
    .filter((value): value is string => typeof value === "string" && value.length > 0);

  return {
    image_ids: imageIds,
    run_ocr: checkboxValue(formData.get("run_ocr")),
    run_analyze: checkboxValue(formData.get("run_analyze")),
    run_prompt: checkboxValue(formData.get("run_prompt")),
    run_tag: checkboxValue(formData.get("run_tag")),
    only_missing: checkboxValue(formData.get("only_missing")),
  };
}

export async function processProjectImagesAction(projectId: string, formData: FormData) {
  await processProjectImages(projectId, buildProjectProcessPayload(formData));

  revalidatePath(`/projects/${projectId}`);
}

export async function processProjectImagesWithStateAction(
  projectId: string,
  _previousState: ProjectProcessResponse | null,
  formData: FormData,
) {
  const result = await processProjectImages(projectId, buildProjectProcessPayload(formData));
  revalidatePath(`/projects/${projectId}`);
  return result;
}

export async function processSelectedProjectImagesWithStateAction(
  projectId: string,
  _previousState: ProjectProcessResponse | null,
  formData: FormData,
) {
  const payload = buildSelectedProjectProcessPayload(formData);
  if (payload.image_ids.length === 0) {
    return {
      project_id: projectId,
      total_candidates: 0,
      processed: 0,
      ocr: { succeeded: 0, failed: 0, skipped: 0 },
      analysis: { succeeded: 0, failed: 0, skipped: 0 },
      prompts: { succeeded: 0, failed: 0, skipped: 0 },
      tags: { succeeded: 0, failed: 0, skipped: 0 },
      errors: [
        {
          image_id: projectId,
          step: "selection",
          message: "请先选择要处理的素材",
        },
      ],
    };
  }

  const result = await processSelectedProjectImages(projectId, payload);
  revalidatePath(`/projects/${projectId}`);
  return result;
}

export async function uploadImageAction(projectId: string, formData: FormData) {
  const file = formData.get("file");
  const filename = optionalString(formData.get("filename"));

  if (!(file instanceof File) || file.size === 0) {
    throw new Error("Image file is required");
  }

  await uploadProjectImage(projectId, {
    file,
    filename,
    autoOcr: checkboxValue(formData.get("auto_ocr")),
    autoAnalyze: checkboxValue(formData.get("auto_analyze")),
    autoPrompt: checkboxValue(formData.get("auto_prompt")),
    autoTag: checkboxValue(formData.get("auto_tag")),
  });

  revalidatePath(`/projects/${projectId}`);
}

export async function runOcrAction(projectId: string, imageId: string) {
  await runImageOcr(imageId);
  revalidatePath(`/projects/${projectId}`);
  revalidatePath(`/images/${imageId}`);
}

export async function runAnalysisAction(projectId: string, imageId: string) {
  await runImageAnalysis(imageId);
  revalidatePath(`/projects/${projectId}`);
  revalidatePath(`/images/${imageId}`);
}

export async function generatePromptsAction(projectId: string, imageId: string) {
  await generateImagePrompts(imageId);
  revalidatePath(`/projects/${projectId}`);
  revalidatePath(`/images/${imageId}`);
}

export async function addImageTagAction(projectId: string, imageId: string, formData: FormData) {
  const name = optionalString(formData.get("name"));
  if (!name) {
    throw new Error("Tag name is required");
  }

  await addImageTag(imageId, { name });
  revalidatePath(`/projects/${projectId}`);
  revalidatePath(`/images/${imageId}`);
}

export async function removeImageTagAction(projectId: string, imageId: string, tagId: string) {
  await removeImageTag(imageId, tagId);
  revalidatePath(`/projects/${projectId}`);
  revalidatePath(`/images/${imageId}`);
}

export async function suggestImageTagsAction(projectId: string, imageId: string) {
  await suggestImageTags(imageId);
  revalidatePath(`/projects/${projectId}`);
  revalidatePath(`/images/${imageId}`);
}

export async function updateImageStatusAction(projectId: string, imageId: string, formData: FormData) {
  await updateImage(imageId, {
    review_status: parseReviewStatus(formData.get("review_status")),
  });

  revalidatePath(`/projects/${projectId}`);
  revalidatePath(`/images/${imageId}`);
}

export async function toggleImageFavoriteAction(projectId: string, imageId: string, favorite: boolean) {
  await updateImage(imageId, {
    favorite,
  });

  revalidatePath(`/projects/${projectId}`);
  revalidatePath(`/images/${imageId}`);
}
