import os
from dotenv import load_dotenv

load_dotenv()

CLAUDE_API_KEY = os.getenv("CLAUDE_API_KEY", "")
CLAUDE_MODEL = "claude-sonnet-4-20250514"
CLAUDE_MAX_TOKENS = 4096

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
COMMON_DIR = os.path.join(DATA_DIR, "common")
COMMON_TREATMENTS_DIR = os.path.join(COMMON_DIR, "treatments")
HOSPITALS_DIR = os.path.join(DATA_DIR, "hospitals")

SECRET_KEY = os.getenv("SECRET_KEY", "autoblog-secret-key-change-me")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin1234")

PORT = int(os.getenv("PORT", 5001))
DEBUG = os.getenv("DEBUG", "true").lower() == "true"
