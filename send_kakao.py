"""STEP 4: 카카오톡 '나와의 채팅'으로 메시지 전송 (간단 테스트용)."""

import sys

from config import TOKEN_FILE
from kakao_client import send_to_me


def main():
    try:
        result = send_to_me("🌅 파이썬 설치 성공!\n아침 뉴스 요약 준비 완료")
    except FileNotFoundError:
        print(f"[오류] {TOKEN_FILE} 이 없습니다. 먼저 python get_token.py 를 실행하세요.")
        sys.exit(1)

    print("=== 메시지 전송 결과 ===")
    print(result)

    if result.get("result_code") == 0:
        print("\n[성공] 스마트폰 카카오톡 '나와의 채팅'을 확인하세요.")
    else:
        print("\n[실패] 전송 실패 — 위 메시지를 확인하세요.")


if __name__ == "__main__":
    main()
