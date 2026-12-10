"""Carga e profiling dos dados brutos (Bronze) de modelos da Hugging Face."""

import json

import pandas as pd

from src.config import RAW_MODELS_PATH


def load_raw_models(path=RAW_MODELS_PATH):
    """Lê o JSON bruto. Falha com mensagem clara se não existir/estiver vazio."""
    if not path.exists() or path.stat().st_size == 0:
        raise FileNotFoundError(
            f"{path} não existe ou está vazio. Rode `python main.py` na raiz "
            "do projeto para extrair os dados da API."
        )
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _is_null(value):
    return value is None or (isinstance(value, float) and value != value)


def _is_empty(value):
    return isinstance(value, (list, dict, str, tuple, set)) and len(value) == 0


def profile_models(models, verbose=True):
    """Gera um perfil por coluna: tipos, nulos, vazios, cardinalidade e exemplo.

    Retorna um DataFrame (uma linha por coluna), ordenado por % de nulos.
    """
    df = pd.DataFrame(models)
    n = len(df)

    linhas = []
    for col in df.columns:
        serie = df[col]
        nulos = int(serie.isna().sum())
        vazios = int(serie.map(_is_empty).sum())
        tipos = sorted(
            serie.dropna().map(lambda v: type(v).__name__).unique().tolist()
        )
        n_unicos = serie.dropna().map(
            lambda v: json.dumps(v, sort_keys=True, default=str)
        ).nunique()
        exemplo = next((v for v in serie if not _is_null(v) and not _is_empty(v)), None)

        linhas.append({
            "coluna": col,
            "tipos": ", ".join(tipos),
            "nulos": nulos,
            "% nulos": round(100 * nulos / n, 1) if n else 0.0,
            "vazios": vazios,
            "únicos": n_unicos,
            "exemplo": str(exemplo)[:60],
        })

    perfil = (
        pd.DataFrame(linhas)
        .sort_values(["% nulos", "coluna"], ascending=[False, True])
        .reset_index(drop=True)
    )

    if verbose:
        print(f"Modelos recebidos: {n}")
        print(f"Colunas: {df.shape[1]}")
        print(perfil.to_string(index=False))

    return perfil