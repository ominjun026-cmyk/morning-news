# 아침 브리핑

서울 날씨, 환율·미국 지수, 국제 뉴스 요약을 매일 카카오톡 "나와의 채팅"으로 보내는 파이썬 프로그램입니다.

- 날씨: Open-Meteo / 금융: yfinance / 뉴스: 구글 뉴스 RSS / 요약: Google Gemini

## 로컬 실행

```
pip install -r requirements.txt
copy config.local.example.py config_local.py    # 키 입력
python get_auth_url.py                          # 카카오 로그인 주소
python get_token.py                             # code 입력 → kakao_token.json 생성
python morning_briefing.py --preview            # 전송 없이 확인
python morning_briefing.py                      # 카카오톡 전송
```

Windows 작업 스케줄러에 `run_briefing.bat` 을 등록하면 PC 에서 정해진 시각에 실행됩니다.

## GitHub Actions

Settings → Secrets and variables → Actions 에 등록합니다.

| 이름 | 내용 |
|---|---|
| `KAKAO_REST_API_KEY` | 카카오 REST API 키 |
| `KAKAO_CLIENT_SECRET` | 사용할 때만 |
| `KAKAO_TOKEN_JSON` | `kakao_token.json` 내용 전체 |
| `GEMINI_API_KEY` | Google AI Studio 키 |
| `GH_PAT` | 이 저장소에만, Secrets 읽기/쓰기 권한만 준 fine-grained 토큰 |

`GH_PAT` 이 필요한 이유: 카카오는 리프레시 토큰의 만료가 한 달 미만으로 남으면 새 토큰을 발급하고 기존 토큰을 폐기합니다. 새 토큰을 Secret 에 다시 저장하지 않으면 약 한 달 뒤 멈춥니다.

`config_local.py`, `kakao_token.json` 은 절대 커밋하지 마세요.
