"""STEP 3: 브라우저에서 받은 code 로 액세스 토큰을 발급합니다.

실행: python get_token.py
"""

import json

import requests

from config import CLIENT_SECRET, REDIRECT_URI, REST_API_KEY, TOKEN_FILE

# STEP 2 브라우저 주소창에서 복사한 code (매번 새로 받아야 함)
AUTH_CODE = "여기에_code_붙여넣기"

TOKEN_URL = "https://kauth.kakao.com/oauth/token"


def main():
    if AUTH_CODE == "여기에_code_붙여넣기":
        print("[안내] get_token.py 파일을 열어 AUTH_CODE 에 code 값을 넣어주세요.")
        print("   code는  python get_auth_url.py  로 받을 수 있습니다.")
        return

    data = {
        "grant_type": "authorization_code",
        "client_id": REST_API_KEY,
        "redirect_uri": REDIRECT_URI,
        "code": AUTH_CODE,
    }
    if CLIENT_SECRET:
        data["client_secret"] = CLIENT_SECRET

    response = requests.post(TOKEN_URL, data=data)
    result = response.json()

    print("=== 토큰 발급 결과 ===")
    print(json.dumps(result, indent=2, ensure_ascii=False))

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



