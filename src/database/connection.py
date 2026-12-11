"""Conexão com o banco de dados PostgreSQL."""

import psycopg2

from src.config import (
    DB_HOST,
    DB_PORT,
    DB_NAME,
    DB_USER,
    DB_PASSWORD,
)


def get_connection():
    """Estabelece e retorna uma conexão com o PostgreSQL."""

    if not DB_PASSWORD:
        raise ValueError("DB_PASSWORD não encontrada no arquivo .env.")

    connection = psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        connect_timeout=10,
    )

    return connection