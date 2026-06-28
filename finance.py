"""
글로벌 금융 지표 수집 (환율, 나스닥 등)

사용 라이브러리: yfinance (야후 파이낸스 데이터)
설치: pip install yfinance
"""

import yfinance as yf


def _fetch_ticker(symbol: str, label: str) -> str:
    """
    yfinance로 종목/지수 1개의 최근 가격과 등락률을 문자열로 반환.
    실패 시 '조회 실패' 문구 반환.
    """
    try:
        ticker = yf.Ticker(symbol)
        # 최근 5일 중 유효한 데이터 사용
        hist = ticker.history(period="5d")
        if hist.empty:
            return f"- {label}: 조회 실패"

        last = hist.iloc[-1]
        price = last["Close"]

        if len(hist) >= 2:
            prev = hist.iloc[-2]["Close"]
            change_pct = ((price - prev) / prev) * 100
            sign = "+" if change_pct >= 0 else ""
            change_text = f" ({sign}{change_pct:.2f}%)"
        else:
            change_text = ""

        # 환율은 소수점 2자리, 지수는 정수에 가깝게
        if "환율" in label:
            return f"- {label}: {price:,.2f}원{change_text}"
        return f"- {label}: {price:,.2f}{change_text}"

    except Exception:
        return f"- {label}: 조회 실패"


def fetch_finance() -> str:
    """금융 지표 섹션 전체 문자열."""
    lines = [
        "📈 2. 글로벌 금융 지표",
        _fetch_ticker("USDKRW=X", "원/달러 환율"),
        _fetch_ticker("^IXIC", "미국 나스닥"),
        _fetch_ticker("^GSPC", "S&P 500"),
    ]
    return "\n".join(lines)
