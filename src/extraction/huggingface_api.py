"""Extração (camada Bronze) de modelos da API da Hugging Face."""

import json
import time
from datetime import datetime, timezone

import requests

from src.config import (
    DEFAULT_MAX_MODELS,
    HF_BASE_PARAMS,
    HF_MODELS_URL,
    HF_TOKEN,
    MAX_RETRIES,
    PAGE_SIZE,
    RAW_DIR,
    RAW_MODELS_META_PATH,
    RAW_MODELS_PATH,
    REQUEST_TIMEOUT,
)

RETRY_STATUS = {429, 500, 502, 503, 504}


def _build_session():
    session = requests.Session()
    session.headers.update({"User-Agent": "end-to-end-hugging-face-pipeline"})
    if HF_TOKEN:
        session.headers["Authorization"] = f"Bearer {HF_TOKEN}"
    return session


def _get_with_retry(session, url, params=None):
    """GET com retry/backoff para erros transitórios (429 e 5xx)."""
    for tentativa in range(1, MAX_RETRIES + 1):
        try:
            response = session.get(url, params=params, timeout=REQUEST_TIMEOUT)
        except (requests.ConnectionError, requests.Timeout) as erro:
            if tentativa == MAX_RETRIES:
                raise
            espera = 2 ** tentativa
            print(f"Falha de conexão ({erro}). Nova tentativa em {espera}s...")
            time.sleep(espera)
            continue

        if response.status_code in RETRY_STATUS and tentativa < MAX_RETRIES:
            espera = int(response.headers.get("Retry-After", 2 ** tentativa))
            print(f"HTTP {response.status_code}. Nova tentativa em {espera}s...")
            time.sleep(espera)
            continue

        response.raise_for_status()
        return response


def extract_models(max_models=DEFAULT_MAX_MODELS, page_size=PAGE_SIZE):
    """Baixa até `max_models` modelos (ordenados por downloads), paginando
    pelo header `Link: rel="next"` da API."""
    session = _build_session()
    params = {**HF_BASE_PARAMS, "limit": min(page_size, max_models)}

    models = []
    url = HF_MODELS_URL
    pagina = 1

    try:
        while url and len(models) < max_models:
            response = _get_with_retry(session, url, params=params)
            page = response.json()

            if not isinstance(page, list):
                raise ValueError(
                    f"Resposta inesperada da API (esperava lista): {str(page)[:200]}"
                )

            models.extend(page)
            print(f"Página {pagina}: HTTP {response.status_code} | "
                  f"+{len(page)} modelos (total {len(models)})")

            # A URL do "next" já carrega todos os parâmetros
            url = response.links.get("next", {}).get("url")
            params = None
            pagina += 1
    except requests.exceptions.RequestException as erro:
        print(f"Erro na requisição: {erro}")
        raise

    return models[:max_models]


def save_raw_json(models, path=RAW_MODELS_PATH, meta_path=RAW_MODELS_META_PATH):
    """Salva a resposta bruta (Bronze) em JSON + um arquivo de metadados."""
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    tmp = path.with_suffix(".json.tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(models, f, ensure_ascii=False)
    tmp.replace(path)  # escrita atômica: não deixa JSON pela metade

    meta = {
        "source": "https://huggingface.co/api/models",
        "extracted_at_utc": datetime.now(timezone.utc).isoformat(),
        "n_models": len(models),
        "sort": HF_BASE_PARAMS["sort"],
    }
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)

    print(f"Salvo: {path} ({len(models)} modelos)")
    return path
