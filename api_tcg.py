"""Comunicação com a Pokémon TCG API."""

from __future__ import annotations

import os
from typing import Any

import requests

from config import API_BASE_URL


class ErroAPI(Exception):
    """Erro amigável ocorrido durante uma consulta à API."""


class PokemonTCGClient:
    def __init__(self) -> None:
        self.sessao = requests.Session()
        self.sessao.headers.update({"User-Agent": "PokeBinderAnalyzer/2.0"})
        chave = os.getenv("POKEMONTCG_API_KEY")
        if chave:
            self.sessao.headers.update({"X-Api-Key": chave})

    def _get(
        self, endpoint: str, parametros: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        try:
            resposta = self.sessao.get(
                f"{API_BASE_URL}/{endpoint.lstrip('/')}",
                params=parametros,
                timeout=30,
            )
            resposta.raise_for_status()
            return resposta.json()
        except requests.exceptions.Timeout as erro:
            raise ErroAPI("A API demorou demais para responder.") from erro
        except requests.exceptions.ConnectionError as erro:
            raise ErroAPI("Sem conexão com a API. Verifique sua internet.") from erro
        except requests.exceptions.HTTPError as erro:
            raise ErroAPI(f"A API retornou um erro: {erro}") from erro
        except (requests.exceptions.RequestException, ValueError) as erro:
            raise ErroAPI(f"Não foi possível consultar a API: {erro}") from erro

    def buscar_cartas(self, nome: str, limite: int = 50) -> list[dict[str, Any]]:
        dados = self._get(
            "cards",
            {"q": f'name:"{nome.strip()}"', "pageSize": limite},
        )
        return [normalizar_carta(carta) for carta in dados.get("data", [])]

    def sugerir_nomes(self, inicio: str, limite: int = 12) -> list[str]:
        """Retorna nomes de cartas que começam com o texto digitado."""
        texto = inicio.strip().replace('"', "")
        if len(texto) < 2:
            return []
        dados = self._get(
            "cards",
            {
                "q": f"name:{texto}*",
                "pageSize": 100,
                "select": "name",
                "orderBy": "name",
            },
        )
        nomes = {
            str(carta.get("name", "")).strip()
            for carta in dados.get("data", [])
            if carta.get("name")
        }
        return sorted(nomes, key=str.casefold)[:limite]

    def buscar_colecao(self, id_colecao: str) -> list[dict[str, Any]]:
        cartas: list[dict[str, Any]] = []
        pagina = 1

        while True:
            dados = self._get(
                "cards",
                {
                    "q": f"set.id:{id_colecao}",
                    "page": pagina,
                    "pageSize": 250,
                    "select": "id,name,number",
                    "orderBy": "number",
                },
            )
            pagina_cartas = dados.get("data", [])
            cartas.extend(pagina_cartas)
            if not pagina_cartas or len(cartas) >= int(
                dados.get("totalCount", len(cartas))
            ):
                return cartas
            pagina += 1


def obter_preco_mercado(carta: dict[str, Any]) -> float:
    precos = carta.get("tcgplayer", {}).get("prices", {})
    prioridades = (
        "normal",
        "holofoil",
        "reverseHolofoil",
        "1stEditionHolofoil",
        "unlimitedHolofoil",
    )

    variantes = [precos.get(nome, {}) for nome in prioridades]
    variantes.extend(
        dados for nome, dados in precos.items() if nome not in prioridades
    )
    for variante in variantes:
        try:
            mercado = variante.get("market")
            if mercado is not None:
                return float(mercado)
        except (AttributeError, TypeError, ValueError):
            continue
    return 0.0


def normalizar_carta(carta: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": str(carta.get("id", "")),
        "nome": carta.get("name") or "Sem nome",
        "colecao": carta.get("set", {}).get("name") or "Desconhecida",
        "raridade": carta.get("rarity") or "Não informada",
        "tipos": ", ".join(carta.get("types") or []) or "Não informado",
        "preco_mercado": obter_preco_mercado(carta),
        "imagem": carta.get("images", {}).get("large")
        or carta.get("images", {}).get("small")
        or "",
    }
