"""
뉴스 AI 요약 (Google Gemini)

1. https://aistudio.google.com/apikey 에서 API 키 발급
2. 로컬: config_local.py 의 GEMINI_API_KEY 에 입력
   GitHub Actions: 저장소 Secrets 에 GEMINI_API_KEY 등록

키가 없거나 호출이 실패하면 기사 앞부분으로 대신하고, 이유를 로그에 남깁니다.
"""

import requests

from config import GEMINI_API_KEY, GEMINI_MODEL

SUMMARY_PROMPT = (
    "아래 뉴스를 한국어 한두 문장, 90자 이내로 요약해줘. "
    "정치적 편향 없이 사실 위주로, 초보자도 이해하기 쉽게 '~다.'로 끝나는 문장으로 써줘. "
    "주어진 내용에 없는 사실은 지어내지 마. "
    "인사말, 안내 문구, 글머리 기호 없이 요약 문장만 출력해. "
    "본문이 부족해도 그 사실을 언급하지 말고 제목만으로 한 문장을 써줘.\n\n"
    "제목: {title}\n"
    "본문: {body}"
)


def _is_placeholder(value: str) -> bool:
    return not value or value.startswith("여기에")


def _simple_fallback(title: str, body: str) -> str:
    """AI 를 못 쓸 때 본문 앞부분으로 대체. 본문이 제목과 같으면 빈 문자열."""
    text = (body or "").replace("Google News", "").strip()
    # 구글 뉴스 RSS 요약은 "제목 언론사" 형태라, 제목을 반복할 뿐이면 생략합니다.
    headline = title.rsplit(" - ", 1)[0].strip()
    if not text or (text.startswith(headline) and len(text) <= len(title) + 5):
        return ""
    return text if len(text) <= 120 else text[:120].rstrip() + "..."


def _summarize_with_gemini(title: str, body: str) -> str:
    if _is_placeholder(GEMINI_API_KEY):
        raise ValueError("GEMINI_API_KEY 가 없습니다")

    response = requests.post(
        f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent",
        # 키를 URL 에 넣으면 에러 메시지에 노출될 수 있어 헤더로 보냅니다.
        headers={"x-goog-api-key": GEMINI_API_KEY},
        json={
            "contents": [
                {"parts": [{"text": SUMMARY_PROMPT.format(title=title, body=body[:2000])}]}
            ],
            # 추론에도 토큰을 쓰는 모델이라 답이 잘리지 않게 넉넉히 둡니다.
            "generationConfig": {"maxOutputTokens": 2048},
        },
        timeout=60,
    )
    if not response.ok:
        raise RuntimeError(f"Gemini HTTP {response.status_code}")

    parts = response.json()["candidates"][0]["content"]["parts"]
    text = "".join(p.get("text", "") for p in parts if not p.get("thought")).strip()
    text = " ".join(text.replace("*", "").split())
    if not text:
        raise RuntimeError("Gemini 응답이 비어 있습니다")
    return text


def summarize_one_news(title: str, body: str) -> str:
    """뉴스 1건을 2~3줄 한국어 요약으로 변환."""
    try:
        return _summarize_with_gemini(title, body)
    except Exception as e:
        print(f"[경고] AI 요약 실패, 원문으로 대체: {type(e).__name__}: {e}")
        return _simple_fallback(title, body)


def summarize_news_list(articles: list[dict]) -> list[dict]:
    """뉴스 dict 리스트에 summary 필드를 추가해서 반환."""
    return [{**a, "summary": summarize_one_news(a["title"], a["body"])} for a in articles]
