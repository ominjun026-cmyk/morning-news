"""
구글 뉴스 RSS에서 국제 뉴스 수집 + 기사 본문 일부 추출

설치:
  pip install feedparser beautifulsoup4 requests lxml
"""

import re
from html import unescape

import feedparser
import requests
from bs4 import BeautifulSoup

from config import NEWS_COUNT

# 구글 뉴스 RSS (국제 경제 / 글로벌 이슈)
GOOGLE_NEWS_RSS = (
    "https://news.google.com/rss/search"
    "?q=%EA%B5%AD%EC%A0%9C+%EA%B2%BD%EC%A0%9C+OR+%EA%B8%80%EB%A1%9C%EB%B2%8C+%EC%9D%B4%EC%8A%88"
    "&hl=ko&gl=KR&ceid=KR:ko"
)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    )
}


def _clean_html(raw_html: str) -> str:
    """RSS 요약 등 HTML 태그 제거."""
    if not raw_html:
        return ""
    text = BeautifulSoup(raw_html, "html.parser").get_text(" ", strip=True)
    return unescape(re.sub(r"\s+", " ", text))


def _fetch_article_text(url: str, max_chars: int = 1500) -> str:
    """
    뉴스 URL에서 본문 텍스트를 최대한 추출합니다.
    사이트마다 구조가 달라 100% 보장은 어렵고, 실패 시 빈 문자열 반환.
    """
    try:
        response = requests.get(url, headers=HEADERS, timeout=12, allow_redirects=True)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")

        # 불필요 태그 제거
        for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
            tag.decompose()

        # 흔한 본문 선택자 순서대로 시도
        selectors = [
            "article",
            "[class*='article']",
            "[class*='content']",
            "[id*='article']",
            "main",
        ]
        for selector in selectors:
            node = soup.select_one(selector)
            if node:
                text = node.get_text(" ", strip=True)
                if len(text) > 120:
                    return text[:max_chars]

        # 마지막 수단: 페이지 전체 텍스트
        text = soup.get_text(" ", strip=True)
        return text[:max_chars] if text else ""

    except Exception:
        return ""


def fetch_news_articles(count: int = NEWS_COUNT) -> list[dict]:
    """
    RSS에서 뉴스 count개를 가져와 dict 리스트로 반환.

    각 dict: {"title", "link", "snippet", "body"}
    """
    feed = feedparser.parse(GOOGLE_NEWS_RSS)
    articles = []
    seen_titles = set()

    for entry in feed.entries:
        title = entry.get("title", "").strip()
        if not title or title in seen_titles:
            continue

        seen_titles.add(title)
        link = entry.get("link", "")
        snippet = _clean_html(entry.get("summary", ""))

        body = _fetch_article_text(link)
        if not body or body.strip() in ("Google News", title):
            body = snippet or title

        articles.append(
            {
                "title": title,
                "link": link,
                "snippet": snippet,
                "body": body or title,
            }
        )

        if len(articles) >= count:
            break

    return articles
