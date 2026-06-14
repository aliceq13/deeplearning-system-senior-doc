import { ReviewResult } from "@/lib/types";
import { mockReview } from "@/lib/mockData";

// 같은 출처(/api)로 호출 → next.config rewrites 가 백엔드(8080)로 프록시.
// 브라우저는 프론트(3000)만 보면 됨(SSH 포트 1개만 포워딩). 백엔드 직접 지정 시 NEXT_PUBLIC_API_BASE 사용.
const BASE = process.env.NEXT_PUBLIC_API_BASE || "";

/** 데모 결과(오류주입 샘플). 백엔드 실패 시 mock 으로 안전 폴백. */
export async function fetchReview(): Promise<ReviewResult> {
  try {
    const res = await fetch(`${BASE}/api/review/demo`, { cache: "no-store" });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    return (await res.json()) as ReviewResult;
  } catch (e) {
    console.warn("백엔드 호출 실패 → mock 사용:", e);
    return mockReview;
  }
}

/** 업로드한 이미지를 백엔드 real 파이프라인(YOLO+OCR+Qwen)으로 검사. */
export async function uploadReview(file: File): Promise<ReviewResult> {
  const fd = new FormData();
  fd.append("image", file);
  const res = await fetch(`${BASE}/api/review`, { method: "POST", body: fd });
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  return (await res.json()) as ReviewResult;
}
