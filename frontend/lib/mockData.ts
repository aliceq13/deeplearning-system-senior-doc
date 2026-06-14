// 자동 생성(샘플 IMG_OCR_6_F_0018602의 실제 라벨). 백엔드 연동 시 교체.
import { ReviewResult } from "@/lib/types";

export const mockReview: ReviewResult = {
  "image_id": "IMG_OCR_6_F_0018602",
  "image_url": "/sample-form.png",
  "width": 2480,
  "height": 3508,
  "fields": [
    {
      "id": 1,
      "bbox": [
        722,
        1810,
        1154,
        1868
      ],
      "text": "890354-98-445488",
      "data_type": 3,
      "ocr_conf": 0.9
    },
    {
      "id": 2,
      "bbox": [
        1977,
        1806,
        2117,
        1866
      ],
      "text": "반가인",
      "data_type": 0,
      "ocr_conf": 0.9
    },
    {
      "id": 3,
      "bbox": [
        671,
        2217,
        810,
        2282
      ],
      "text": "강원도",
      "data_type": 0,
      "ocr_conf": 0.9
    },
    {
      "id": 4,
      "bbox": [
        1084,
        2218,
        1224,
        2286
      ],
      "text": "청양군",
      "data_type": 0,
      "ocr_conf": 0.9
    },
    {
      "id": 5,
      "bbox": [
        1514,
        2219,
        1647,
        2288
      ],
      "text": "덕평리",
      "data_type": 0,
      "ocr_conf": 0.9
    },
    {
      "id": 6,
      "bbox": [
        1897,
        2224,
        1985,
        2278
      ],
      "text": "981",
      "data_type": 2,
      "ocr_conf": 0.9
    },
    {
      "id": 7,
      "bbox": [
        622,
        2322,
        849,
        2399
      ],
      "text": "부산광역시",
      "data_type": 0,
      "ocr_conf": 0.9
    },
    {
      "id": 8,
      "bbox": [
        1914,
        2329,
        2000,
        2388
      ],
      "text": "771",
      "data_type": 2,
      "ocr_conf": 0.9
    },
    {
      "id": 9,
      "bbox": [
        1096,
        2690,
        1160,
        2739
      ],
      "text": "66",
      "data_type": 2,
      "ocr_conf": 0.9
    },
    {
      "id": 10,
      "bbox": [
        1228,
        2691,
        1274,
        2752
      ],
      "text": "4",
      "data_type": 2,
      "ocr_conf": 0.9
    },
    {
      "id": 11,
      "bbox": [
        1358,
        2691,
        1388,
        2738
      ],
      "text": "6",
      "data_type": 2,
      "ocr_conf": 0.9
    },
    {
      "id": 12,
      "bbox": [
        566,
        2783,
        794,
        2860
      ],
      "text": "대구광역시",
      "data_type": 0,
      "ocr_conf": 0.9
    },
    {
      "id": 13,
      "bbox": [
        873,
        2788,
        1017,
        2860
      ],
      "text": "유성구",
      "data_type": 0,
      "ocr_conf": 0.9
    },
    {
      "id": 14,
      "bbox": [
        1135,
        2781,
        1329,
        2849
      ],
      "text": "정발산동",
      "data_type": 0,
      "ocr_conf": 0.9
    },
    {
      "id": 15,
      "bbox": [
        1440,
        2791,
        1528,
        2847
      ],
      "text": "897",
      "data_type": 2,
      "ocr_conf": 0.9
    },
    {
      "id": 16,
      "bbox": [
        1764,
        2785,
        2109,
        2848
      ],
      "text": "102-5297-7154",
      "data_type": 3,
      "ocr_conf": 0.9
    },
    {
      "id": 17,
      "bbox": [
        819,
        2882,
        1200,
        2954
      ],
      "text": "035226-4984881",
      "data_type": 3,
      "ocr_conf": 0.9
    }
  ],
  "issues": [
    {
      "field_id": 7,
      "type": "region_conflict",
      "severity": "error",
      "message": "'부산광역시 청양군'은 없는 주소예요.",
      "fix": "시와 군이 서로 맞는지 확인해 주세요.",
      "bbox": [
        622,
        2322,
        849,
        2399
      ]
    },
    {
      "field_id": 1,
      "type": "format_error",
      "severity": "warning",
      "message": "주민등록번호 형식이 평소와 달라요.",
      "fix": "앞 6자리, 뒤 7자리(예: 000000-0000000)인지 확인해 주세요.",
      "bbox": [
        722,
        1810,
        1154,
        1868
      ]
    }
  ],
  "summary": {
    "checked": 17,
    "errors": 1,
    "warnings": 1
  }
};
