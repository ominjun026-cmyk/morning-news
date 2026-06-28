"""
서울 날씨 + 미세먼지 정보 수집

사용 API: Open-Meteo (무료, API 키 불필요)
필요 라이브러리: pip install requests
"""

import requests

from config import SEOUL_LAT, SEOUL_LON

# Open-Meteo WMO 날씨 코드 → 한글 설명
WEATHER_LABELS = {
    0: "맑음",
    1: "대체로 맑음",
    2: "약간 흐림",
    3: "흐림",
    45: "안개",
    48: "안개",
    51: "이슬비",
    53: "이슬비",
    55: "이슬비",
    61: "비",
    63: "비",
    65: "폭우",
    71: "눈",
    73: "눈",
    75: "폭설",
    80: "소나기",
    81: "소나기",
    82: "강한 소나기",
    95: "뇌우",
    96: "뇌우",
    99: "강한 뇌우",
}

# PM2.5 기준 (대기환경보전법 / WHO 혼합 기준을 단순화)
PM25_LEVELS = [
    (15, "좋음"),
    (35, "보통"),
    (75, "나쁨"),
    (9999, "매우 나쁨"),
]

# 비/눈 코드 → 우산 필요
RAIN_SNOW_CODES = {51, 53, 55, 61, 63, 65, 71, 73, 75, 80, 81, 82, 95, 96, 99}


def _pm25_label(value: float) -> str:
    """PM2.5 수치를 '좋음/보통/나쁨' 등급으로 변환."""
    for limit, label in PM25_LEVELS:
        if value <= limit:
            return label
    return "매우 나쁨"


def fetch_weather() -> dict:
    """
    서울 날씨 정보를 dict로 반환합니다.

    반환 예:
    {
        "current_temp": 18.5,
        "high_temp": 22.0,
        "condition": "맑음",
        "pm25": 12.3,
        "dust_label": "좋음",
        "umbrella": "불필요",
        "rain_prob": 20,
    }
    """
    weather_url = (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={SEOUL_LAT}&longitude={SEOUL_LON}"
        "&current=temperature_2m,weather_code"
        "&daily=temperature_2m_max,precipitation_probability_max,weather_code"
        "&timezone=Asia%2FSeoul&forecast_days=1"
    )
    air_url = (
        "https://air-quality-api.open-meteo.com/v1/air-quality"
        f"?latitude={SEOUL_LAT}&longitude={SEOUL_LON}"
        "&current=pm2_5&timezone=Asia%2FSeoul"
    )

    weather_res = requests.get(weather_url, timeout=15)
    weather_res.raise_for_status()
    weather = weather_res.json()

    pm25 = None
    dust_label = "정보 없음"
    try:
        air_res = requests.get(air_url, timeout=15)
        air_res.raise_for_status()
        pm25 = air_res.json()["current"]["pm2_5"]
        dust_label = _pm25_label(pm25)
    except Exception:
        pass

    current_code = weather["current"]["weather_code"]
    daily_code = weather["daily"]["weather_code"][0]
    rain_prob = weather["daily"]["precipitation_probability_max"][0]

    need_umbrella = rain_prob >= 50 or daily_code in RAIN_SNOW_CODES or current_code in RAIN_SNOW_CODES

    return {
        "current_temp": weather["current"]["temperature_2m"],
        "high_temp": weather["daily"]["temperature_2m_max"][0],
        "condition": WEATHER_LABELS.get(current_code, "알 수 없음"),
        "pm25": pm25,
        "dust_label": dust_label,
        "umbrella": "필요 ☂️" if need_umbrella else "불필요",
        "rain_prob": rain_prob,
    }


def format_weather_section(city: str, data: dict) -> str:
    """브리핑 본문에 넣을 날씨 섹션 문자열."""
    pm25_text = f"{data['pm25']:.0f}㎍/㎥ ({data['dust_label']})" if data["pm25"] is not None else data["dust_label"]

    return (
        f"☀️ 1. 오늘 날씨 ({city})\n"
        f"- 현재 {data['current_temp']:.0f}°C / 낮 최고 {data['high_temp']:.0f}°C, {data['condition']}\n"
        f"- 미세먼지(PM2.5): {pm25_text}\n"
        f"- 강수확률 {data['rain_prob']}% → 우산 {data['umbrella']}"
    )
