import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

# A2A Agents
IMAGE_PORT = int(os.getenv("IMAGE_PORT", "9101"))
VISION_PORT = int(os.getenv("VISION_PORT", "9102"))
STORY_PORT = int(os.getenv("STORY_PORT", "9103"))
STORY_TEXT_PORT = int(os.getenv("STORY_TEXT_PORT", "9104"))
AGENTS = [
    f"http://localhost:{p}"
    for p in (IMAGE_PORT, VISION_PORT, STORY_PORT, STORY_TEXT_PORT)
]

# Ollama
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen3-vl:8b-instruct")
REQUEST_TIMEOUT = int(os.getenv("OLLAMA_TIMEOUT", "180"))
OLLAMA_NUM_CTX = int(os.getenv("OLLAMA_NUM_CTX", "8192"))


# Image agent configuration
MFLUX_BIN = os.getenv("MFLUX_BIN", "mflux-generate-z-image-turbo")
IMAGE_WIDTH = int(os.getenv("IMAGE_WIDTH", "1280"))
IMAGE_HEIGHT = int(os.getenv("IMAGE_HEIGHT", "496"))
IMAGE_STEPS = int(os.getenv("IMAGE_STEPS", "9"))
IMAGE_QUANTIZE = os.getenv("IMAGE_QUANTIZE", "8")
MAX_IMAGE_GENERATION_TRY = 5
MAX_STORY_TEXT_GENERATION_TRY = 5

# TTS MCP
TTS_PYTHON = PROJECT_ROOT / "mcp/tts/.venv/bin/python"
TTS_SERVER = PROJECT_ROOT / "mcp/tts/server.py"
