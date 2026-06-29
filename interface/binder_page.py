from __future__ import annotations

from collections.abc import Callable
from typing import Any

import customtkinter as ctk

from . import theme
from .components import CardList, PageTitle, PreviewPanel


class BinderPage(ctk.CTkFrame):
    def __init__(self, master: Any, on_remove: Callable[[], None],
                 on_progress: Callable[[], None],
                 on_select: Callable[[dict[str, Any]], None]) -> None:
        super().__init__(master, fg_color=theme.BACKGROUND)
        PageTitle(self, "Meu Binder",
                  "Sua coleção é salva automaticamente em CSV.").pack(
                      fill="x", padx=30, pady=(26, 18))
        toolbar = ctk.CTkFrame(self, fg_color="transparent")
        toolbar.pack(fill="x", padx=30, pady=(0, 12))
        self.count = ctk.CTkLabel(toolbar, text="  0 cartas  ", height=32,
                                  fg_color=theme.SURFACE, corner_radius=8,
                                  font=theme.font(10, "bold"),
                                  text_color=theme.TEXT_SECONDARY)
        self.count.pack(side="left")
        ctk.CTkButton(
            toolbar, text="Progresso da coleção", command=on_progress,
            cursor="hand2", fg_color=theme.PRIMARY,
            hover_color=theme.PRIMARY_HOVER,
        ).pack(side="right")
        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=30, pady=(0, 26))
        self.list = CardList(body, on_select)
        self.list.pack(side="left", fill="both", expand=True, padx=(0, 16))
        self.preview = PreviewPanel(body, "Remover do Binder", on_remove,
                                    theme.ERROR)
        self.preview.pack(side="right", fill="y")

    def set_cards(self, cards: list[dict[str, Any]]) -> None:
        self.count.configure(text=f"  ●  {len(cards)} carta(s) na coleção  ")
        self.list.set_items(cards)
