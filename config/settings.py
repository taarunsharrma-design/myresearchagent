import os
from dotenv import load_dotenv

load_dotenv()

# API Keys
SERPER_API_KEY = os.getenv("SERPER_API_KEY", "").strip()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()

# Model settings
FACT_CHECK_MODEL = os.getenv("FACT_CHECK_MODEL", "gpt-4o-mini")
PRIMARY_MODEL = os.getenv("PRIMARY_MODEL", "gpt-4o-mini")
SUMMARIZATION_MODEL = os.getenv("SUMMARIZATION_MODEL", "")

# Workflow settings
CONFIDENCE_THRESHOLD = float(os.getenv("CONFIDENCE_THRESHOLD", "0.8"))
MAX_RETRIES = int(os.getenv("MAX_RETRIES", "2"))
ADD_MAX_RESULT = int(os.getenv("ADD_MAX_RESULT", "2"))


def validate_worker_keys(require_serper: bool = True) -> None:
    missing = []
    if require_serper and not SERPER_API_KEY:
        missing.append("SERPER_API_KEY")
    if not OPENAI_API_KEY:
        missing.append("OPENAI_API_KEY")
    if missing:
        raise ValueError(f"Set up {', '.join(missing)}")


if os.getenv("REQUIRE_AGENT_KEYS", "").lower() in {"1", "true", "yes"}:
    validate_worker_keys()
