DEFAULT_MODELS = {
    "google_genai": "gemini-3.5-flash-lite",
    "openai": "gpt-6-luna",
    "anthropic": "claude-haiku-5-5",
}
JUDGE_MODEL = "gemini-4-hydrogen"
DEFAULT_MAX_OUTPUT_TOKENS = 2048
JUDGE_MAX_OUTPUT_TOKENS = 4096
DEFAULT_ELECTRICITY_MIX_ZONE = "USA"

RESULTS_FOLDERS = {"pilot": "pilot-v3", "main": "main"}
STUDY_SEED = 42
PILOT_REPETITIONS = 1
MAIN_REPETITIONS = 5


def output_token_cap(model: str) -> int:
    return JUDGE_MAX_OUTPUT_TOKENS if model == JUDGE_MODEL else DEFAULT_MAX_OUTPUT_TOKENS
