"""
브리핑 메시지 조립

카카오톡 텍스트는 한 건에 200자까지라, 글자 수로 자르지 않고 내용 단위로 나눕니다.
  - 첫 메시지: 날짜 + 날씨 + 금융
  - 이후: 뉴스 1건당 메시지 1건 (버튼을 누르면 해당 기사로 이동)
"""

from datetime import datetime, timedelta, timezone

from config import CITY_NAME, NEWS_COUNT
from finance import fetch_finance
from kakao_client import KAKAO_TEXT_MAX_LEN
from news import fetch_news_articles
from summarizer import summarize_news_list
from weather import fetch_weather, format_weather_section

# GitHub Actions 서버는 UTC 라서 한국 시간을 직접 지정해야 날짜가 하루 밀리지 않습니다.
KST = timezone(timedelta(hours=9))


def _shorten(text: str, max_len: int) -> str:
    """max_len 을 넘으면 되도록 문장이 끝나는 곳에서 줄입니다."""
    if len(text) <= max_len:
        return text
    cut = text[: max_len - 1]
    end = cut.rfind("다.")
    return cut[: end + 2] if end >= max_len // 3 else cut.rstrip() + "…"


def _overview_messages() -> list[dict]:
    now = datetime.now(KST)
    title = f"🌅 {now.month}월 {now.day}일({'월화수목금토일'[now.weekday()]}) 아침 브리핑"
    try:
        weather = format_weather_section(CITY_NAME, fetch_weather())
    except Exception as e:  # 날씨가 실패해도 나머지 브리핑은 보냅니다.
        print(f"[경고] 날씨 조회 실패: {type(e).__name__}")
        weather = f"☀️ 오늘 날씨 ({CITY_NAME})\n- 조회 실패"
    finance = fetch_finance()

    combined = f"{title}\n\n{weather}\n\n{finance}"
    if len(combined) <= KAKAO_TEXT_MAX_LEN:
        return [{"text": combined}]
    return [{"text": f"{title}\n\n{weather}"}, {"text": finance}]


def _news_message(number: int, total: int, item: dict) -> dict:
    head = _shorten(f"📰 뉴스 {number}/{total}\n{item['title']}", 110)
    text = head
    if item["summary"]:
        text += "\n\n" + _shorten(item["summary"], KAKAO_TEXT_MAX_LEN - len(head) - 2)
    return {"text": text, "link": item["link"], "button": "기사 보기"}


def build_messages() -> list[dict]:
    """카카오톡으로 보낼 메시지 목록. 각 항목은 text 와 선택 항목 link, button."""
    messages = _overview_messages()
    news = summarize_news_list(fetch_news_articles(count=NEWS_COUNT))
    messages += [_news_message(i, len(news), item) for i, item in enumerate(news, start=1)]
    return messages
