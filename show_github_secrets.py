"""
GitHub Secrets 등록용 값을 출력합니다.

실행: python show_github_secrets.py
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main():
    print("=" * 60)
    print("GitHub Secrets 등록 가이드")
    print("=" * 60)
    print()
    print("GitHub 저장소 > Settings > Secrets and variables > Actions")
    print()
    print("[주의] 아래에 실제 비밀값이 출력됩니다. 화면을 공유하거나 캡처하지 마세요.")
    print("[AI 요약] GEMINI_API_KEY 도 Secret 으로 등록하세요. (https://aistudio.google.com/apikey)")
    print("[토큰 자동 저장] GH_PAT 도 등록하세요. 만드는 법은 README 참고.")
    print()

    rest_key = ""
    try:
        from config_local import REST_API_KEY as key  # type: ignore

        rest_key = key
    except Exception:
        pass

    print("[Secret 이름] KAKAO_REST_API_KEY")
    print("[값]")
    print(rest_key or "(config_local.py 확인)")
    print()

    client_secret = None
    try:
        from config_local import CLIENT_SECRET as cs  # type: ignore

        client_secret = cs
    except Exception:
        pass

    if client_secret:
        print("[Secret 이름] KAKAO_CLIENT_SECRET")
        print("[값]")
        print(client_secret)
        print()
    else:
        print("[Secret] KAKAO_CLIENT_SECRET → OFF면 등록 생략")
        print()

    token_path = ROOT / "kakao_token.json"
    print("[Secret 이름] KAKAO_TOKEN_JSON")
    print("[값] JSON 한 줄:")
    print()
    if token_path.exists():
        data = json.loads(token_path.read_text(encoding="utf-8"))
        print(json.dumps(data, ensure_ascii=False, separators=(",", ":")))
    else:
        print("(kakao_token.json 없음)")

    print()
    print("=" * 60)


if __name__ == "__main__":
    main()
