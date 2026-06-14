// 백엔드 파이프라인 계약 (DESIGN.md §3과 일치)
export type Bbox = [number, number, number, number]; // [x1,y1,x2,y2] 픽셀
export type Severity = "error" | "warning" | "success";
export type IssueType = "region_conflict" | "missing_required" | "format_error" | "context_warning";

export interface Region {
  id: number;
  bbox: Bbox;
  conf: number;
}

export interface OcrField {
  id: number;
  bbox: Bbox;
  text: string;
  data_type: 0 | 1 | 2 | 3; // 0 한국어 1 외국어 2 숫자 3 혼합
  ocr_conf: number;
}

export interface Issue {
  field_id: number;
  type: IssueType;
  severity: Severity;
  message: string; // 무엇이·왜 (쉬운 말, 존댓말)
  fix?: string;    // 어떻게 고치는지
  bbox: Bbox;
}

export interface ReviewResult {
  image_id: string;
  image_url: string;
  width: number;
  height: number;
  fields: OcrField[];
  issues: Issue[];
  summary: { checked: number; errors: number; warnings: number };
}
