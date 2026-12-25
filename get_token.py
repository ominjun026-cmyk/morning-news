"""STEP 3: 브라우저에서 받은 code 로 액세스 토큰을 발급합니다.

실행: python get_token.py
"""

import json

import requests

from config import CLIENT_SECRET, REDIRECT_URI, REST_API_KEY, TOKEN_FILE

TOKEN_URL = "https://kauth.kakao.com/oauth/token"


def main():
    auth_code = input("브라우저 주소창의 code 값을 붙여넣으세요: ").strip()
    if not auth_code:
        print("[안내] code는  python get_auth_url.py  로 받을 수 있습니다.")
        return

    data = {
        "grant_type": "authorization_code",
        "client_id": REST_API_KEY,
        "redirect_uri": REDIRECT_URI,
        "code": auth_code,
    }
    if CLIENT_SECRET:
        data["client_secret"] = CLIENT_SECRET

    response = requests.post(TOKEN_URL, data=data, timeout=15)
    result = response.json()

    print("=== 토큰 발급 결과 ===")
    # 토큰 값 자체는 화면에 남기지 않습니다.
    print("받은 항목:", ", ".join(result) if "access_token" in result else result)

    if "access_token" not in result:
        print("\n[실패] 토큰 발급 실패")
        return

    with open(TOKEN_FILE, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    scope = result.get("scope", "")
    print(f"\n[성공] {TOKEN_FILE} 에 저장했습니다.")
    if "talk_message" in scope:
        print("[성공] talk_message 동의 포함 — 메시지 전송 가능")
    else:
        print("[주의] talk_message 가 없습니다. get_auth_url.py 로 다시 로그인하세요.")


if __name__ == "__main__":
    main()



