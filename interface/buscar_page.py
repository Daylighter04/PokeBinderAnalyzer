from __future__ import annotations

from collections.abc import Callable
from typing import Any

import customtkinter as ctk

from . import theme
from .components import CardList, PageTitle, PreviewPanel


class BuscarPage(ctk.CTkFrame):
    ALL_COLLECTIONS = "Todas as coleções"

    def __init__(self, master: Any, on_search: Callable[[str], None],
                 on_add: Callable[[], None],
                 on_select: Callable[[dict[str, Any]], None],
                 on_suggest: Callable[[str], None]) -> None:
        super().__init__(master, fg_color=theme.BACKGROUND)
        self.on_search = on_search
        self.on_suggest = on_suggest
        self.results: list[dict[str, Any]] = []
        self._suggest_job: str | None = None
        PageTitle(self, "Encontre sua próxima carta",
                  "Pesquise na Pokémon TCG API e filtre por coleção.").pack(
                      fill="x", padx=30, pady=(26, 18))
        search_box = ctk.CTkFrame(self, fg_color=theme.CARD,
                                  corner_radius=theme.RADIUS,
                                  border_width=1, border_color=theme.BORDER)
        search_box.pack(fill="x", padx=30, pady=(0, 14))
        search_icon = ctk.CTkLabel(search_box, text="⌕", width=30,
                                   font=theme.font(24),
                                   text_color=theme.PRIMARY)
        search_icon.pack(side="left", padx=(16, 0))
        self.entry = ctk.CTkEntry(
            search_box, placeholder_text="Digite o nome de uma carta...",
            height=44, border_color=theme.BORDER, fg_color=theme.SIDEBAR,
            font=theme.font(12),
        )
        self.entry.pack(side="left", fill="x", expand=True,
                        padx=(8, 10), pady=16)
        self.entry.bind("<Return>", lambda _e: self.search())
        self.entry.bind("<KeyRelease>", self._schedule_suggestions)
        self.search_button = ctk.CTkButton(
            search_box, text="Buscar", width=120, height=44, cursor="hand2",
            fg_color=theme.PRIMARY, hover_color=theme.PRIMARY_HOVER,
            font=theme.font(12, "bold"), command=self.search,
        )
        self.search_button.pack(side="right", padx=(0, 16), pady=16)
        self.suggestions = ctk.CTkFrame(self, fg_color=theme.CARD,
                                        corner_radius=10, border_width=1,
                                        border_color=theme.BORDER)
        toolbar = ctk.CTkFrame(self, fg_color="transparent")
        toolbar.pack(fill="x", padx=30, pady=(0, 10))
        self.status = ctk.CTkLabel(toolbar, text="  ●  Pronto para pesquisar  ",
                                   fg_color=theme.SURFACE, corner_radius=7,
                                   text_color=theme.TEXT_SECONDARY,
                                   font=theme.font(9, "bold"), height=30)
        self.status.pack(side="left")
        self.filter = ctk.CTkComboBox(
            toolbar, values=[self.ALL_COLLECTIONS], width=240,
            fg_color=theme.CARD, border_color=theme.BORDER,
            button_color=theme.PRIMARY, button_hover_color=theme.PRIMARY_HOVER,
            dropdown_fg_color=theme.CARD, state="readonly",
            command=lambda _value: self.apply_filter(),
        )
        self.filter.set(self.ALL_COLLECTIONS)
        self.filter.pack(side="right")
        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=30, pady=(0, 26))
        self.list = CardList(body, on_select)
        self.list.pack(side="left", fill="both", expand=True, padx=(0, 16))
        self.preview = PreviewPanel(body, "Adicionar ao Binder", on_add,
                                    theme.SUCCESS)
        self.preview.pack(side="right", fill="y")

    def search(self) -> None:
        query = self.entry.get().strip()
        if query:
            self.hide_suggestions()
            self.on_search(query)

    def _schedule_suggestions(self, event: Any) -> None:
        if event.keysym in {"Return", "Up", "Down", "Escape"}:
            return
        if self._suggest_job:
            self.after_cancel(self._suggest_job)
        text = self.entry.get().strip()
        if len(text) < 2:
            self.hide_suggestions()
            return
        self._suggest_job = self.after(450, lambda: self.on_suggest(text))

    def show_suggestions(self, names: list[str]) -> None:
        for child in self.suggestions.winfo_children():
            child.destroy()
        if not names:
            self.hide_suggestions()
            return
        for name in names:
            ctk.CTkButton(
                self.suggestions, text=name, anchor="w", height=32,
                fg_color="transparent", hover_color=theme.CARD_HOVER,
                command=lambda value=name: self.use_suggestion(value),
            ).pack(fill="x", padx=5, pady=2)
        self.suggestions.place(in_=self.entry, relx=0, rely=1.08,
                               relwidth=1, anchor="nw")
        self.suggestions.lift()

    def hide_suggestions(self) -> None:
        self.suggestions.place_forget()

    def use_suggestion(self, name: str) -> None:
        self.entry.delete(0, "end")
        self.entry.insert(0, name)
        self.hide_suggestions()
        self.search()

    def set_loading(self, loading: bool) -> None:
        self.search_button.configure(state="disabled" if loading else "normal",
                                     text="Buscando..." if loading else "Buscar")
        self.status.configure(text="  ◌  Consultando a Pokémon TCG API...  " if loading
                              else self.status.cget("text"))

    def set_results(self, results: list[dict[str, Any]]) -> None:
        self.results = results
        collections = sorted({str(card["colecao"]) for card in results},
                             key=str.casefold)
        self.filter.configure(values=[self.ALL_COLLECTIONS, *collections])
        self.filter.set(self.ALL_COLLECTIONS)
        self.apply_filter()

    def apply_filter(self) -> None:
        collection = self.filter.get()
        filtered = [card for card in self.results
                    if collection == self.ALL_COLLECTIONS
                    or card["colecao"] == collection]
        self.list.set_items(filtered)
        self.status.configure(
            text=f"  ●  {len(filtered)} de {len(self.results)} carta(s) exibida(s)  "
            if self.results else "  Nenhuma carta encontrada  ")
