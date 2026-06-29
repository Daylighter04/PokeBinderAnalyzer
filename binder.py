"""Persistência e regras do binder digital."""

from __future__ import annotations

from typing import Any

import pandas as pd

from config import BINDER_ARQUIVO, COLUNAS


def binder_vazio() -> pd.DataFrame:
    return pd.DataFrame(columns=COLUNAS)


def salvar_binder(binder: pd.DataFrame) -> None:
    temporario = BINDER_ARQUIVO.with_suffix(".tmp")
    binder[COLUNAS].to_csv(temporario, index=False, encoding="utf-8")
    temporario.replace(BINDER_ARQUIVO)


def carregar_binder() -> pd.DataFrame:
    if not BINDER_ARQUIVO.exists():
        binder = binder_vazio()
        salvar_binder(binder)
        return binder

    try:
        binder = pd.read_csv(BINDER_ARQUIVO, dtype={"id": str})
    except (pd.errors.EmptyDataError, pd.errors.ParserError, OSError):
        binder = binder_vazio()

    for coluna in COLUNAS:
        if coluna not in binder.columns:
            binder[coluna] = 0.0 if coluna == "preco_mercado" else ""

    binder = binder[COLUNAS].copy()
    binder["preco_mercado"] = pd.to_numeric(
        binder["preco_mercado"], errors="coerce"
    ).fillna(0.0)
    for coluna in set(COLUNAS) - {"preco_mercado"}:
        binder[coluna] = binder[coluna].fillna("").astype(str)
    salvar_binder(binder)
    return binder


def adicionar_carta(
    binder: pd.DataFrame, carta: dict[str, Any]
) -> tuple[pd.DataFrame, bool]:
    if str(carta["id"]) in binder["id"].astype(str).values:
        return binder, False
    nova_linha = pd.DataFrame([carta], columns=COLUNAS)
    atualizado = (
        nova_linha
        if binder.empty
        else pd.concat([binder, nova_linha], ignore_index=True)
    )
    salvar_binder(atualizado)
    return atualizado, True


def remover_carta(binder: pd.DataFrame, id_carta: str) -> pd.DataFrame:
    atualizado = binder[binder["id"].astype(str) != str(id_carta)].reset_index(
        drop=True
    )
    salvar_binder(atualizado)
    return atualizado


def calcular_estatisticas(binder: pd.DataFrame) -> dict[str, Any]:
    precos = pd.to_numeric(binder["preco_mercado"], errors="coerce").fillna(0.0)
    precos_validos = precos[precos > 0]
    mais_cara = None

    if not precos_validos.empty:
        indice = precos.idxmax()
        mais_cara = {
            "nome": binder.loc[indice, "nome"],
            "preco": float(precos.loc[indice]),
        }

    return {
        "total": len(binder),
        "valor_total": float(precos.sum()),
        "preco_medio": float(precos_validos.mean()) if not precos_validos.empty else 0,
        "mais_cara": mais_cara,
        "por_colecao": binder["colecao"].value_counts(),
        "por_raridade": binder["raridade"].value_counts(),
    }


def id_colecao_da_carta(id_carta: str) -> str:
    return id_carta.rsplit("-", 1)[0] if "-" in id_carta else ""


def formatar_preco(valor: Any) -> str:
    try:
        preco = float(valor)
    except (TypeError, ValueError):
        preco = 0
    return f"US$ {preco:,.2f}" if preco > 0 else "Sem preço"
