"""Ponto de entrada: extrai da API (Bronze raw) e faz o profiling inicial.

Uso:
    python main.py                      # extrai 1000 modelos e perfila
    python main.py --max-models 200     # extração menor (bom para testar)
    python main.py --skip-extract       # só perfila o JSON já salvo
"""

import argparse

from src.config import DEFAULT_MAX_MODELS
from src.extraction.huggingface_api import extract_models, save_raw_json
from src.profiling.data_profiler import load_raw_models, profile_models


def parse_args():
    parser = argparse.ArgumentParser(description="Pipeline Hugging Face - Bronze")
    parser.add_argument("--max-models", type=int, default=DEFAULT_MAX_MODELS,
                        help="quantidade de modelos a extrair")
    parser.add_argument("--skip-extract", action="store_true",
                        help="não chama a API; usa o JSON já salvo em data/raw")
    return parser.parse_args()


def main():
    args = parse_args()

    if not args.skip_extract:
        models = extract_models(max_models=args.max_models)
        save_raw_json(models)

    models = load_raw_models()
    profile_models(models)


if __name__ == "__main__":
    main()