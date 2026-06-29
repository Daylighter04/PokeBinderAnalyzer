"""Criação e exportação dos gráficos do binder."""

from __future__ import annotations

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.figure import Figure

from config import PASTA_GRAFICOS


def criar_figura_resumo(binder: pd.DataFrame) -> Figure:
    figura = Figure(figsize=(11, 4.6), dpi=100, facecolor="#111827")
    eixo_colecao = figura.add_subplot(121)
    eixo_raridade = figura.add_subplot(122)

    colecoes = binder["colecao"].value_counts().head(8).sort_values()
    raridades = binder["raridade"].value_counts().head(8).sort_values()

    colecoes.plot(kind="barh", ax=eixo_colecao, color="#2563eb")
    raridades.plot(kind="barh", ax=eixo_raridade, color="#7c3aed")
    eixo_colecao.set_title("Cartas por coleção", fontweight="bold")
    eixo_raridade.set_title("Cartas por raridade", fontweight="bold")

    for eixo in (eixo_colecao, eixo_raridade):
        eixo.set_xlabel("Quantidade")
        eixo.set_ylabel("")
        eixo.set_facecolor("#111827")
        eixo.tick_params(colors="#cbd5e1")
        eixo.xaxis.label.set_color("#cbd5e1")
        eixo.title.set_color("#f8fafc")
        eixo.grid(axis="x", color="#334155", alpha=0.55)
        for borda in eixo.spines.values():
            borda.set_color("#334155")

    figura.tight_layout(pad=2)
    return figura


def salvar_graficos(binder: pd.DataFrame) -> list[str]:
    PASTA_GRAFICOS.mkdir(exist_ok=True)
    caminhos: list[str] = []

    dados_graficos = [
        (
            binder["colecao"].value_counts().head(15).sort_values(),
            "Quantidade de cartas por coleção",
            "#2563eb",
            "cartas_por_colecao.png",
        ),
        (
            binder["raridade"].value_counts().head(15).sort_values(),
            "Quantidade de cartas por raridade",
            "#7c3aed",
            "cartas_por_raridade.png",
        ),
    ]

    for dados, titulo, cor, arquivo in dados_graficos:
        figura, eixo = plt.subplots(figsize=(10, max(5, len(dados) * 0.45)))
        dados.plot(kind="barh", ax=eixo, color=cor)
        eixo.set_title(titulo)
        eixo.set_xlabel("Quantidade")
        figura.tight_layout()
        caminho = PASTA_GRAFICOS / arquivo
        figura.savefig(caminho, dpi=150)
        plt.close(figura)
        caminhos.append(str(caminho))

    precos = pd.to_numeric(binder["preco_mercado"], errors="coerce").fillna(0)
    top = binder.assign(preco=precos)
    top = top[top["preco"] > 0].nlargest(10, "preco")
    if not top.empty:
        rotulos = top["nome"] + " (" + top["colecao"] + ")"
        figura, eixo = plt.subplots(figsize=(10, max(5, len(top) * 0.55)))
        eixo.barh(rotulos.iloc[::-1], top["preco"].iloc[::-1], color="#f59e0b")
        eixo.set_title("Top 10 cartas mais caras")
        eixo.set_xlabel("Preço de mercado (US$)")
        figura.tight_layout()
        caminho = PASTA_GRAFICOS / "top_10_mais_caras.png"
        figura.savefig(caminho, dpi=150)
        plt.close(figura)
        caminhos.append(str(caminho))

    return caminhos
