"""
브리핑 본문 조립

weather, finance, news 모듈 결과를 하나의 긴 문자열로 합칩니다.
"""

from datetime import datetime, timedelta, timezone

from config import CITY_NAME, NEWS_COUNT
from finance import fetch_finance
from news import fetch_news_articles
from summarizer import summarize_news_list
from weather import fetch_weather, format_weather_section

# GitHub Actions 서버는 UTC 라서 한국 시간을 직접 지정해야 날짜가 하루 밀리지 않습니다.
KST = timezone(timedelta(hours=9))


def build_briefing_text() -> str:
    """
    아침 브리핑 전체 텍스트 생성.
    (카카오 전송 전 미리보기용으로도 사용)
    """
    today = datetime.now(KST).strftime("%Y년 %m월 %d일")

    # 1) 날씨
    try:
        weather_section = format_weather_section(CITY_NAME, fetch_weather())
    except Exception as e:  # 날씨가 실패해도 나머지 브리핑은 보냅니다.
        print(f"[경고] 날씨 조회 실패: {type(e).__name__}")
        weather_section = f"☀️ 1. 오늘 날씨 ({CITY_NAME})\n- 조회 실패"

    # 2) 금융
    finance_section = fetch_finance()

    # 3) 뉴스 + AI 요약
    articles = fetch_news_articles(count=NEWS_COUNT)
    summarized = summarize_news_list(articles)

    news_lines = ["📰 3. 국제 뉴스 주요 브리핑"]
    for i, item in enumerate(summarized, start=1):
        news_lines.append(f"\n▪ {i}. {item['title']}")
        if item["summary"]:
            news_lines.append(item["summary"])

    news_section = "\n".join(news_lines)

    # 전체 합치기
    briefing = (
        f"[🌅 오늘의 아침 시사 브리핑]\n"
        f"{today}\n\n"
        f"{weather_section}\n\n"
        f"{finance_section}\n\n"
        f"{news_section}"
    )

    return briefing
