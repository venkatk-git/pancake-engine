import os
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_BASE_URL = os.getenv(
    "GROQ_BASE_URL",
    "https://api.groq.com/openai/v1/chat/completions",
)
DEFAULT_MODEL = os.getenv("DEFAULT_MODEL", "llama3-8b-8192")
REQUEST_TIMEOUT_SECONDS = int(os.getenv("REQUEST_TIMEOUT_SECONDS", "60"))
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./users.db")
ROADMAPS_DIR = os.getenv("ROADMAPS_DIR", "roadmaps")
MERMAID_INK_BASE_URL = os.getenv("MERMAID_INK_BASE_URL", "https://mermaid.ink/img/")
MERMAID_INK_TIMEOUT_SECONDS = int(os.getenv("MERMAID_INK_TIMEOUT_SECONDS", "30"))
MERMAID_OUTPUT_FORMAT = os.getenv("MERMAID_OUTPUT_FORMAT", "svg").lower()
MERMAID_BG_COLOR = os.getenv("MERMAID_BG_COLOR", "white")
