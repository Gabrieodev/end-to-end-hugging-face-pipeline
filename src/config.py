"""Configurações centrais do projeto (caminhos, URL da API e parâmetros)."""

import os
from pathlib import Path

try:
    from dotenv import load_dotenv
except ImportError:  # python-dotenv é opcional
    load_dotenv = None

ROOT_DIR = Path(__file__).resolve().parents[1]

if load_dotenv:
    load_dotenv(ROOT_DIR / ".env")

# --- Caminhos -----------------------------------------------------------
DATA_DIR = ROOT_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"

RAW_MODELS_PATH = RAW_DIR / "huggingface_models.json"
RAW_MODELS_META_PATH = RAW_DIR / "huggingface_models.meta.json"

# --- API ----------------------------------------------------------------
HF_MODELS_URL = "https://huggingface.co/api/models"
HF_TOKEN = os.getenv("HF_TOKEN") or None

REQUEST_TIMEOUT = 30          # segundos
MAX_RETRIES = 5
PAGE_SIZE = 100               # modelos por requisição
DEFAULT_MAX_MODELS = 1000     # total de modelos por extração

# Campos extras pedidos à API (a lista básica já vem por padrão)
HF_EXPAND_FIELDS = [
    "author",
    "createdAt",
    "downloads",
    "downloadsAllTime",
    "likes",
    "trendingScore",
    "pipeline_tag",
    "library_name",
    "tags",
    "config",
    "safetensors",
    "evalResults",
    "cardData",
    "baseModels",
    "inference",
    "inferenceProviderMapping",
    "transformersInfo",
    "gguf",
    "gated",
    "lastModified",
    "sha",
    "siblings",
    "spaces",
    "widgetData",
    "disabled",
    "private",
    "xetEnabled",
]

HF_BASE_PARAMS = {
    "sort": "downloads",
    "direction": -1,
    "expand[]": HF_EXPAND_FIELDS,
}

# --- PostgreSQL ---------------------------------------------------------
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "5432"))
DB_NAME = os.getenv("DB_NAME", "ai_models_db")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD")