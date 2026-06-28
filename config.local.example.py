# 이 파일을 config_local.py 로 복사한 뒤 본인 값을 채우세요.

REST_API_KEY = "여기에_REST_API_키"
CLIENT_SECRET = None

# AI 요약: gemini (로컬 PC 추천, 무료)
LLM_PROVIDER = "gemini"
GEMINI_API_KEY = "여기에_Gemini_API_키"
GEMINI_MODEL = "gemini-2.0-flash"

# GitHub Models 는 로컬에서 PAT 가 있을 때만 사용
# LLM_PROVIDER = "github"
# GITHUB_MODELS_TOKEN = "ghp_..."
# GITHUB_MODEL = "openai/gpt-4o-mini"
