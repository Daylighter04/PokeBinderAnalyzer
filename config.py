"""Configurações compartilhadas pelo PokéBinder Analyzer."""

from pathlib import Path


PASTA_PROJETO = Path(__file__).resolve().parent
BINDER_ARQUIVO = PASTA_PROJETO / "meu_binder.csv"
PASTA_GRAFICOS = PASTA_PROJETO / "graficos"
API_BASE_URL = "https://api.pokemontcg.io/v2"

COLUNAS = [
    "id",
    "nome",
    "colecao",
    "raridade",
    "tipos",
    "preco_mercado",
    "imagem",
]
