"""STEP 2: 브라우저에서 열 로그인 URL을 출력합니다.

실행: python get_auth_url.py
"""

from config import REDIRECT_URI, REST_API_KEY

auth_url = (
    "https://kauth.kakao.com/oauth/authorize"
    f"?client_id={REST_API_KEY}"
    f"&redirect_uri={REDIRECT_URI}"
    "&response_type=code"
    "&scope=talk_message"
)

print("=" * 60)
print("아래 주소 전체를 복사해서 브라우저 주소창에 붙여넣으세요.")
print("=" * 60)
print()
print(auth_url)
print()
print("=" * 60)
print("로그인 후 주소창이 이렇게 바뀝니다:")
print("  http://localhost:8080/oauth?code=XXXXXXXX")
print()
print("code= 뒤 ~ & 앞까지 복사한 뒤 config.py 옆 get_token.py 의")
print("AUTH_CODE 에 붙여넣고  python get_token.py  를 실행하세요.")
print("=" * 60)
