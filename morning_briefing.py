"""
매일 아침 브리핑 생성 + 카카오톡 전송 (메인 실행 파일)

처음 1회 설치:
  pip install -r requirements.txt

실행:
  python morning_briefing.py          # 브리핑 생성 후 카카오 전송
  python morning_briefing.py --preview  # 카톡 보내지 않고 화면에만 출력
"""

import argparse
import sys

# Windows 터미널에서 이모지 출력 오류 방지
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

from briefing import build_messages
from kakao_client import KakaoLoginExpired, send_messages


def main():
    parser = argparse.ArgumentParser(description="아침 시사 브리핑")
    parser.add_argument(
        "--preview",
        action="store_true",
        help="카카오톡으로 보내지 않고 터미널에만 출력",
    )
    args = parser.parse_args()

    print("브리핑을 만드는 중입니다... (30초~1분 정도 걸릴 수 있어요)")
    print("-" * 50)

    try:
        messages = build_messages()
    except Exception as e:
        print(f"[오류] 브리핑 생성 실패: {e}")
        sys.exit(1)

    print("\n\n----- 다음 메시지 -----\n".join(m["text"] for m in messages))
    print("-" * 50)

    if args.preview:
        print("[미리보기 모드] 카카오톡으로는 보내지 않았습니다.")
        return

    print("카카오톡으로 전송 중...")
    try:
        results = send_messages(messages)
    except FileNotFoundError:
        print("[오류] kakao_token.json 이 없습니다.")
        print("       먼저 python get_token.py 로 토큰을 발급하세요.")
        sys.exit(1)

    except KakaoLoginExpired as e:
        print(f"[오류] {e}")
        sys.exit(1)

    success = bool(results) and all(r.get("result_code") == 0 for r in results)
    if success:
        print(f"[성공] 카카오톡 '나와의 채팅'으로 {len(results)}건 전송 완료!")
    else:
        print("[실패] 일부 메시지 전송에 실패했습니다:")
        for i, r in enumerate(results, start=1):
            print(f"  {i}번째: {r}")
        sys.exit(1)


if __name__ == "__main__":
    main()
  
