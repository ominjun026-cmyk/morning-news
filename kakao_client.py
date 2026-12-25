"""카카오톡 '나에게 보내기' API 호출 모듈."""

import json
import time

import requests

from config import CLIENT_SECRET, REST_API_KEY, TOKEN_FILE

# 카카오 텍스트 메시지 1건당 최대 글자 수 (API 제한)
KAKAO_TEXT_MAX_LEN = 200


def _load_tokens():
    with open(TOKEN_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def _save_tokens(tokens):
    with open(TOKEN_FILE, "w", encoding="utf-8") as f:
        json.dump(tokens, f, ensure_ascii=False, indent=2)


class KakaoLoginExpired(RuntimeError):
    """리프레시 토큰까지 만료돼 다시 로그인해야 하는 상태."""


def refresh_access_token(tokens):
    """액세스 토큰이 만료됐을 때 refresh_token으로 새 토큰을 받습니다."""
    data = {
        "grant_type": "refresh_token",
        "client_id": REST_API_KEY,
        "refresh_token": tokens["refresh_token"],
    }
    if CLIENT_SECRET:
        data["client_secret"] = CLIENT_SECRET

    response = requests.post(
        "https://kauth.kakao.com/oauth/token", data=data, timeout=15
    )
    result = response.json()

    if "access_token" not in result:
        if result.get("error_code") == "KOE322":
            raise KakaoLoginExpired(
                "카카오 로그인이 만료됐습니다. get_auth_url.py → get_token.py 로 다시 로그인한 뒤 "
                "KAKAO_TOKEN_JSON Secret 을 새 값으로 바꿔 주세요."
            )
        raise RuntimeError(f"토큰 갱신 실패: {result.get('error_code') or result.get('error')}")

    tokens["access_token"] = result["access_token"]
    # 만료가 1달 미만으로 남으면 카카오가 새 리프레시 토큰을 주고 기존 것은 폐기합니다.
    # 새 토큰을 저장하지 않으면 다음 실행부터 실패합니다. (워크플로가 Secret 에 다시 저장)
    if "refresh_token" in result:
        tokens["refresh_token"] = result["refresh_token"]
    _save_tokens(tokens)
    return tokens


def _post_text(access_token, text):
    """텍스트 메시지 1건을 카카오톡 '나와의 채팅'으로 보냅니다."""
    message = {
        "object_type": "text",
        "text": text,
        "link": {
            "web_url": "https://news.google.com",
            "mobile_web_url": "https://news.google.com",
        },
        "button_title": "뉴스 더보기",
    }

    return requests.post(
        "https://kapi.kakao.com/v2/api/talk/memo/default/send",
        headers={
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/x-www-form-urlencoded;charset=utf-8",
        },
        data={"template_object": json.dumps(message, ensure_ascii=False)},
        timeout=15,
    )


def split_for_kakao(text: str, max_len: int = KAKAO_TEXT_MAX_LEN) -> list[str]:
    """
    카카오 API는 text 한 건당 약 200자 제한이 있어서,
    긴 브리핑을 줄 단위로 잘라 여러 메시지로 나눕니다.
    """
    lines = text.split("\n")
    chunks = []
    current = ""

    for line in lines:
        # 한 줄이 max_len보다 길면 강제로 자름
        while len(line) > max_len:
            if current:
                chunks.append(current)
                current = ""
            chunks.append(line[:max_len])
            line = line[max_len:]

        candidate = f"{current}\n{line}" if current else line
        if len(candidate) <= max_len:
            current = candidate
        else:
            chunks.append(current)
            current = line

    if current:
        chunks.append(current)

    return chunks


def send_to_me(text: str) -> dict:
    """짧은 메시지 1건 전송."""
    tokens = _load_tokens()
    response = _post_text(tokens["access_token"], text)
    result = response.json()

    if result.get("code") == -401:
        tokens = refresh_access_token(tokens)
        response = _post_text(tokens["access_token"], text)
        result = response.json()

    return result


def send_long_message(text: str) -> list[dict]:
    """
    긴 브리핑 문자열을 여러 카카오 메시지로 나눠 순서대로 전송합니다.
    """
    # "[12/34]\n" 머리말까지 합쳐 200자를 넘지 않도록 여유를 둡니다.
    parts = split_for_kakao(text, KAKAO_TEXT_MAX_LEN - 10)
    total = len(parts)
    results = []

    tokens = _load_tokens()

    for i, part in enumerate(parts, start=1):
        header = f"[{i}/{total}]\n" if total > 1 else ""
        body = header + part

        response = _post_text(tokens["access_token"], body)
        result = response.json()

        if result.get("code") == -401:
            tokens = refresh_access_token(tokens)
            response = _post_text(tokens["access_token"], body)
            result = response.json()

        results.append(result)

        if result.get("result_code") != 0:
            break

        # 연속 전송 시 카카오 서버 부담을 줄이기 위한 짧은 대기
        if i < total:
            time.sleep(0.3)

    return results
