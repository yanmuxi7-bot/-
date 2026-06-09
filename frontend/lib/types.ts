export type Project = {
  id: string;
  name: string;
  description: string | null;
  default_auto_ocr: boolean;
  default_auto_analyze: boolean;
  default_auto_prompt: boolean;
  default_auto_tag: boolean;
  created_at: string;
  updated_at: string;
};

export type ProjectListResponse = {
  items: Project[];
  total: number;
};

export type ProjectStats = {
  total_images: number;
  favorite_images: number;
  status_counts: Record<ReviewStatus, number>;
  ocr_counts: {
    succeeded: number;
    failed: number;
    missing: number;
  };
  analysis_counts: {
    succeeded: number;
    failed: number;
    missing: number;
  };
  prompt_counts: {
    has_prompts: number;
    missing: number;
  };
  tag_counts: {
    tagged: number;
    untagged: number;
  };
  top_tags: Array<{
    name: string;
    count: number;
  }>;
};

export type ProjectProcessRequest = {
  run_ocr: boolean;
  run_analyze: boolean;
  run_prompt: boolean;
  run_tag: boolean;
  only_missing: boolean;
  review_status: ReviewStatus | null;
  favorite: boolean | null;
  limit: number;
};

export type ProjectProcessSelectedRequest = {
  image_ids: string[];
  run_ocr: boolean;
  run_analyze: boolean;
  run_prompt: boolean;
  run_tag: boolean;
  only_missing: boolean;
};

export type ProjectProcessStepStats = {
  succeeded: number;
  failed: number;
  skipped: number;
};

export type ProjectProcessResponse = {
  project_id: string;
  total_candidates: number;
  processed: number;
  ocr: ProjectProcessStepStats;
  analysis: ProjectProcessStepStats;
  prompts: ProjectProcessStepStats;
  tags: ProjectProcessStepStats;
  errors: Array<{
    image_id: string;
    step: string;
    message: string;
  }>;
};

export type OCRStatus = "pending" | "succeeded" | "failed";

export type OCRResult = {
  id: string;
  image_id: string;
  text: string;
  language: string | null;
  status: OCRStatus;
  error_message: string | null;
  created_at: string;
  updated_at: string;
};

export type AnalysisStatus = "pending" | "succeeded" | "failed";

export type AnalysisResult = {
  id: string;
  image_id: string;
  status: AnalysisStatus;
  summary: string;
  hook: string | null;
  selling_points: string[];
  pain_points: string[];
  audience: string | null;
  visual_elements: string[];
  copywriting: string | null;
  call_to_action: string | null;
  language: string | null;
  raw_result: Record<string, unknown> | null;
  error_message: string | null;
  created_at: string;
  updated_at: string;
};

export type PromptType = "text_to_image_prompt" | "video_prompt" | "creative_brief";

export type PromptResult = {
  id: string;
  image_id: string;
  prompt_type: PromptType;
  content: string;
  source_snapshot: Record<string, unknown> | null;
  created_at: string;
  updated_at: string;
};

export type PromptListResponse = {
  items: PromptResult[];
  total: number;
};

export type ReviewStatus = "pending" | "analyzed" | "adopted" | "launched" | "discarded";

export type Tag = {
  id: string;
  name: string;
  category: string | null;
  color: string | null;
  created_at: string;
};

export type TagListResponse = {
  items: Tag[];
  total: number;
};

export type ImageAsset = {
  id: string;
  project_id: string;
  filename: string;
  url: string;
  mime_type: string;
  width: number | null;
  height: number | null;
  size_bytes: number;
  review_status: ReviewStatus;
  favorite: boolean;
  created_at: string;
  ocr: OCRResult | null;
  analysis: AnalysisResult | null;
  prompts: PromptResult[];
  tags: Tag[];
};

export type ImageListResponse = {
  items: ImageAsset[];
  total: number;
};

export type ImageExportJson = {
  image: {
    id: string;
    project_id: string;
    filename: string;
    url: string;
    width: number | null;
    height: number | null;
    mime_type: string;
    size_bytes: number;
    created_at: string;
  };
  tags: Array<{
    id: string;
    name: string;
    category: string | null;
    color: string | null;
  }>;
  ocr: {
    status: OCRStatus;
    text: string;
    language: string | null;
    error_message: string | null;
  } | null;
  analysis: {
    status: AnalysisStatus;
    summary: string;
    hook: string | null;
    selling_points: string[];
    pain_points: string[];
    audience: string | null;
    visual_elements: string[];
    copywriting: string | null;
    call_to_action: string | null;
    error_message: string | null;
  } | null;
  prompts: Record<PromptType, string | null>;
};
