"""
뉴스 AI 요약 (Gemini 또는 GitHub Models)

로컬 PC (Gemini, 무료):
  1. https://aistudio.google.com/apikey 에서 API 키 발급
  2. config_local.py 에 GEMINI_API_KEY 입력
  3. LLM_PROVIDER = "gemini"

GitHub Actions (GitHub Models, 별도 AI 키 불필요):
  - workflow 에서 LLM_PROVIDER=github, GITHUB_TOKEN 자동 사용

추가 설치 없음 (requests 만 사용)
"""

import requests

from config import (
    GEMINI_API_KEY,
    GEMINI_MODEL,
    GITHUB_MODEL,
    GITHUB_MODELS_TOKEN,
    LLM_PROVIDER,
)

SUMMARY_PROMPT = (
    "아래 뉴스를 한국어로 2~3줄 핵심 요약해줘. "
    "정치적 편향 없이 사실 위주로, 초보자도 이해하기 쉽게.\n\n"
    "제목: {title}\n"
    "본문: {body}"
)


def _is_placeholder(value: str) -> bool:
    return not value or value.startswith("여기에")


def _simple_fallback(title: str, body: str) -> str:
    """AI 키가 없거나 오류일 때 RSS/본문 앞부분으로 대체."""
    text = body if body and body != title else title
    text = text.replace("Google News", "").strip()
    if len(text) <= 120:
        return text

    parts = text.replace(". ", ".\n").split("\n")
    picked = []
    total = 0
    for part in parts:
        part = part.strip()
        if not part:
            continue
        picked.append(part)
        total += len(part)
        if total >= 100 or len(picked) >= 2:
            break
    return "\n".join(picked) if picked else text[:120] + "..."


def _summarize_with_gemini(title: str, body: str) -> str:
    """Google AI Studio Gemini API (무료 티어)."""
    if _is_placeholder(GEMINI_API_KEY):
        raise ValueError("GEMINI_API_KEY 가 없습니다")

    url = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent"
    prompt = SUMMARY_PROMPT.format(title=title, body=body[:2000])

    response = requests.post(
        url,
        params={"key": GEMINI_API_KEY},
        json={
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {
                "temperature": 0.4,
                "maxOutputTokens": 220,
            },
        },
        timeout=30,
    )
    response.raise_for_status()
    data = response.json()

    return data["candidates"][0]["content"]["parts"][0]["text"].strip()


def _summarize_with_github(title: str, body: str) -> str:
    """GitHub Models API (Actions 의 GITHUB_TOKEN 또는 PAT)."""
    if not GITHUB_MODELS_TOKEN:
        raise ValueError("GITHUB_TOKEN 또는 GITHUB_MODELS_TOKEN 이 없습니다")

    prompt = SUMMARY_PROMPT.format(title=title, body=body[:2000])

    response = requests.post(
        "https://models.github.ai/inference/chat/completions",
        headers={
            "Authorization": f"Bearer {GITHUB_MODELS_TOKEN}",
            "Content-Type": "application/json",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        },
        json={
            "model": GITHUB_MODEL,
            "messages": [
                {
                    "role": "system",
                    "content": "당신은 아침 뉴스 브리핑을 작성하는 전문 기자입니다.",
                },
                {"role": "user", "content": prompt},
            ],
            "temperature": 0.4,
            "max_tokens": 220,
        },
        timeout=60,
    )
    response.raise_for_status()
    data = response.json()

    return data["choices"][0]["message"]["content"].strip()


def summarize_one_news(title: str, body: str) -> str:
    """뉴스 1건을 2~3줄 한국어 요약으로 변환."""
    fallback = _simple_fallback(title, body)

    try:
        if LLM_PROVIDER == "github":
            return _summarize_with_github(title, body)
        return _summarize_with_gemini(title, body)
    except Exception:
        return fallback


def summarize_news_list(articles: list[dict]) -> list[dict]:
    """뉴스 dict 리스트에 summary 필드를 추가해서 반환."""
    result = []
    for article in articles:
        summary = summarize_one_news(article["title"], article["body"])
        result.append({**article, "summary": summary})
    return result
