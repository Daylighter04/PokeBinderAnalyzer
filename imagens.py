"""Download, redimensionamento e cache das imagens das cartas."""

from __future__ import annotations

from io import BytesIO
from threading import Lock

import requests
from PIL import Image


class CarregadorImagens:
    def __init__(self) -> None:
        self._cache: dict[tuple[str, tuple[int, int]], Image.Image] = {}
        self._lock = Lock()
        self._sessao = requests.Session()
        self._sessao.headers.update({"User-Agent": "PokeBinderAnalyzer/2.0"})

    def carregar(self, url: str, tamanho: tuple[int, int]) -> Image.Image:
        chave = (url, tamanho)
        with self._lock:
            imagem_cache = self._cache.get(chave)
        if imagem_cache is not None:
            return imagem_cache.copy()

        resposta = self._sessao.get(url, timeout=20)
        resposta.raise_for_status()
        imagem = Image.open(BytesIO(resposta.content)).convert("RGBA")
        imagem.thumbnail(tamanho, Image.Resampling.LANCZOS)

        with self._lock:
            self._cache[chave] = imagem.copy()
        return imagem
