"""All settings in one place. Values come from the .env file."""

import os

from dotenv import load_dotenv

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))

# ---- Server ----
HOST = os.getenv("HOST", "127.0.0.1")
PORT = int(os.getenv("PORT", "5000"))
DEBUG = os.getenv("FLASK_DEBUG", "true").lower() == "true"

# ---- Frontend addresses allowed to call this API (CORS) ----
ALLOWED_ORIGINS = [
    "http://127.0.0.1:5500",
    "http://localhost:5500",
]

# ---- Limits ----
MAX_REQUEST_BYTES = 3 * 1024 * 1024      # whole request
MAX_CODE_CHARS = 2_000_000               # code sent for scan / fix / AI
MAX_RUN_CODE_CHARS = 20_000              # code sent to the Python runner
RUN_TIMEOUT_SECONDS = 5

# ---- Groq AI ----
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")

# ---- Python code runner (/run) ----
# It runs user code on this computer, so it is OFF unless you turn it on.
ENABLE_CODE_RUNNER = os.getenv("ENABLE_CODE_RUNNER", "false").lower() == "true"
