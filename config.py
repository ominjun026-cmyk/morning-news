"""
공통 설정 (GitHub Actions + 로컬 공용)

비밀값(API 키, 토큰)은 config_local.py 또는 GitHub Secrets 에 넣으세요.
"""

import os

# --- 카카오 API ---
REST_API_KEY = os.environ.get("KAKAO_REST_API_KEY", "")
REDIRECT_URI = "http://localhost:8080/oauth"
CLIENT_SECRET = os.environ.get("KAKAO_CLIENT_SECRET") or None
TOKEN_FILE = "kakao_token.json"

# --- AI 요약 설정 ---
# Google AI Studio (Gemini) — https://aistudio.google.com/apikey
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
GEMINI_MODEL = os.environ.get("GEMINI_MODEL") or "gemini-3.5-flash-lite"

# --- 브리핑 설정 ---
CITY_NAME = "서울"
SEOUL_LAT = 37.5665
SEOUL_LON = 126.9780
NEWS_COUNT = 3

# 로컬 PC 전용 설정 (Git에 올라가지 않음)
try:
    from config_local import *  # noqa: F403
except ImportError:
    pass
