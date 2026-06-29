from __future__ import annotations

from collections.abc import Callable
from typing import Any

import customtkinter as ctk

from . import theme


class Sidebar(ctk.CTkFrame):
    ITEMS = (("buscar", "⌕", "Buscar cartas"),
             ("binder", "▣", "Meu Binder"),
             ("estatisticas", "▥", "Estatísticas"))

    def __init__(self, master: Any, navigate: Callable[[str], None]) -> None:
        super().__init__(master, width=230, corner_radius=0,
                         fg_color=theme.SIDEBAR)
        self.pack_propagate(False)
        self.buttons: dict[str, ctk.CTkButton] = {}
        brand = ctk.CTkFrame(self, fg_color="transparent")
        brand.pack(fill="x", padx=24, pady=(30, 34))
        badge = ctk.CTkLabel(brand, text="PB", width=45, height=45,
                             fg_color=theme.PRIMARY, corner_radius=12,
                             font=theme.font(15, "bold"))
        badge.pack(side="left", padx=(0, 12))
        wordmark = ctk.CTkFrame(brand, fg_color="transparent")
        wordmark.pack(side="left", fill="x", expand=True)
        ctk.CTkLabel(wordmark, text="POKÉBINDER", anchor="w",
                     font=theme.font(16, "bold")).pack(fill="x")
        ctk.CTkLabel(wordmark, text="ANALYZER", anchor="w",
                     font=theme.font(9, "bold"),
                     text_color=theme.PRIMARY).pack(fill="x")
        ctk.CTkLabel(self, text="NAVEGAÇÃO", anchor="w",
                     font=theme.font(8, "bold"),
                     text_color=theme.TEXT_SECONDARY).pack(fill="x", padx=24,
                                                           pady=(0, 8))
        for key, icon, label in self.ITEMS:
            button = ctk.CTkButton(
                self, text=f" {icon}    {label}", anchor="w", height=48,
                corner_radius=9, fg_color="transparent",
                hover_color=theme.CARD_HOVER, cursor="hand2",
                font=theme.font(13, "bold"),
                command=lambda page=key: navigate(page),
            )
            button.pack(fill="x", padx=14, pady=4)
            self.buttons[key] = button
        footer = ctk.CTkFrame(self, fg_color=theme.SURFACE,
                              corner_radius=10)
        footer.pack(side="bottom", fill="x", padx=14, pady=18)
        ctk.CTkLabel(footer, text="●  API conectada", anchor="w",
                     text_color=theme.SUCCESS,
                     font=theme.font(9, "bold")).pack(fill="x", padx=12,
                                                       pady=(10, 2))
        ctk.CTkLabel(footer, text="PokéBinder Analyzer 2.0", anchor="w",
                     text_color=theme.TEXT_SECONDARY,
                     font=theme.font(8)).pack(fill="x", padx=12,
                                              pady=(0, 10))

    def set_active(self, page: str) -> None:
        for key, button in self.buttons.items():
            button.configure(fg_color=theme.PRIMARY if key == page
                             else "transparent")
