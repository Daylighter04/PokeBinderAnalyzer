from __future__ import annotations

from typing import Any

import customtkinter as ctk
from PIL import ImageTk

from api_tcg import PokemonTCGClient
from binder import (adicionar_carta, calcular_estatisticas, carregar_binder,
                    formatar_preco, id_colecao_da_carta, remover_carta)
from config import PASTA_GRAFICOS
from graficos import criar_figura_resumo, salvar_graficos
from imagens import CarregadorImagens

from . import theme
from .binder_page import BinderPage
from .buscar_page import BuscarPage
from .estatisticas_page import EstatisticasPage
from .sidebar import Sidebar
from .utils import UiDispatcher


class PokeBinderApp(ctk.CTk):
    def __init__(self) -> None:
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("dark-blue")
        super().__init__(fg_color=theme.BACKGROUND)
        self.title("PokéBinder Analyzer")
        self.geometry("1440x900")
        self.minsize(1180, 760)

        self.client = PokemonTCGClient()
        self.binder = carregar_binder()
        self.image_loader = CarregadorImagens()
        self.dispatcher = UiDispatcher(self)
        self.selected_search: dict[str, Any] | None = None
        self.selected_binder: dict[str, Any] | None = None
        self._image_tokens = {"search": 0, "binder": 0}
        self._images: dict[str, ImageTk.PhotoImage] = {}
        self._suggestion_token = 0

        self.sidebar = Sidebar(self, self.show_page)
        self.sidebar.pack(side="left", fill="y")
        shell = ctk.CTkFrame(self, fg_color=theme.BACKGROUND,
                             corner_radius=0)
        shell.pack(side="right", fill="both", expand=True)
        self._build_header(shell)
        self.page_host = ctk.CTkFrame(shell, fg_color=theme.BACKGROUND,
                                      corner_radius=0)
        self.page_host.pack(fill="both", expand=True)
        self._build_pages()
        self.refresh_all()
        self.show_page("buscar")

    def _build_header(self, master: Any) -> None:
        header = ctk.CTkFrame(master, height=92, corner_radius=0,
                              fg_color=theme.SIDEBAR,
                              border_width=0)
        header.pack(fill="x")
        header.pack_propagate(False)
        title_box = ctk.CTkFrame(header, fg_color="transparent")
        title_box.pack(side="left", padx=30)
        ctk.CTkLabel(title_box, text="PokéBinder Analyzer", anchor="w",
                     font=theme.font(20, "bold")).pack(fill="x")
        ctk.CTkLabel(title_box, text="CENTRAL DA SUA COLEÇÃO", anchor="w",
                     font=theme.font(8, "bold"),
                     text_color=theme.TEXT_SECONDARY).pack(fill="x")
        summary = ctk.CTkFrame(header, fg_color="transparent")
        summary.pack(side="right", padx=30)
        value_chip = ctk.CTkFrame(summary, fg_color=theme.SURFACE,
                                  corner_radius=10, border_width=1,
                                  border_color=theme.BORDER)
        value_chip.pack(side="right", padx=(10, 0))
        ctk.CTkLabel(value_chip, text="VALOR DO BINDER",
                     font=theme.font(8, "bold"),
                     text_color=theme.TEXT_SECONDARY).pack(anchor="w", padx=14,
                                                           pady=(8, 0))
        self.total_value = ctk.CTkLabel(value_chip, text="US$ 0.00",
                                        font=theme.font(14, "bold"),
                                        text_color=theme.SUCCESS)
        self.total_value.pack(anchor="w", padx=14, pady=(0, 8))
        count_chip = ctk.CTkFrame(summary, fg_color=theme.SURFACE,
                                  corner_radius=10, border_width=1,
                                  border_color=theme.BORDER)
        count_chip.pack(side="right")
        ctk.CTkLabel(count_chip, text="COLEÇÃO",
                     font=theme.font(8, "bold"),
                     text_color=theme.TEXT_SECONDARY).pack(anchor="w", padx=14,
                                                           pady=(8, 0))
        self.total_count = ctk.CTkLabel(count_chip, text="0 cartas",
                                        font=theme.font(14, "bold"),
                                        text_color=theme.PRIMARY)
        self.total_count.pack(anchor="w", padx=14, pady=(0, 8))

    def _build_pages(self) -> None:
        self.pages: dict[str, ctk.CTkFrame] = {}
        self.search_page = BuscarPage(
            self.page_host, self.search, self.add_selected,
            lambda card: self.select_card("search", card),
            self.request_suggestions,
        )
        self.binder_page = BinderPage(
            self.page_host, self.remove_selected, self.show_progress,
            lambda card: self.select_card("binder", card),
        )
        self.stats_page = EstatisticasPage(self.page_host,
                                            self.export_charts)
        self.pages.update(buscar=self.search_page, binder=self.binder_page,
                          estatisticas=self.stats_page)
        for page in self.pages.values():
            page.place(relx=0, rely=0, relwidth=1, relheight=1)

    def show_page(self, name: str) -> None:
        self.pages[name].tkraise()
        self.sidebar.set_active(name)

    def search(self, query: str) -> None:
        self.search_page.set_loading(True)
        self.dispatcher.run(
            lambda: self.client.buscar_cartas(query),
            self.search_page.set_results, self.show_error,
            lambda: self.search_page.set_loading(False),
        )

    def request_suggestions(self, text: str) -> None:
        self._suggestion_token += 1
        token = self._suggestion_token

        def show(names: list[str]) -> None:
            if token == self._suggestion_token:
                self.search_page.show_suggestions(names)

        self.dispatcher.run(lambda: self.client.sugerir_nomes(text), show,
                            lambda _error: None)

    def select_card(self, source: str, card: dict[str, Any]) -> None:
        if source == "search":
            self.selected_search = card
            preview = self.search_page.preview
        else:
            self.selected_binder = card
            preview = self.binder_page.preview
        preview.show(card)
        self._image_tokens[source] += 1
        token = self._image_tokens[source]
        url = self._preview_url(str(card.get("imagem", "")))
        if not url or url.lower() == "nan":
            preview.image_error()
            return

        def apply(image: Any) -> None:
            if token != self._image_tokens[source]:
                return
            photo = ImageTk.PhotoImage(image, master=preview.image)
            preview.set_image(photo)
            self._images[source] = photo

        self.dispatcher.run(
            lambda: self.image_loader.carregar(url, (260, 350)), apply,
            lambda _error: preview.image_error()
            if token == self._image_tokens[source] else None,
        )

    @staticmethod
    def _preview_url(url: str) -> str:
        """Prefere a imagem menor da API, suficiente para o preview da UI."""
        return url.replace("/large.", "/small.")

    def add_selected(self) -> None:
        card = self.selected_search
        if card is None:
            self.show_message("Adicionar carta",
                              "Selecione uma carta nos resultados.")
            return
        self.binder, added = adicionar_carta(self.binder, card)
        if not added:
            self.show_message("Carta duplicada",
                              "Essa carta já está no seu binder.", "warning")
            return
        self.refresh_all()
        self.show_message("Carta adicionada",
                          f"{card['nome']} agora está no seu binder.", "success")

    def remove_selected(self) -> None:
        card = self.selected_binder
        if card is None:
            self.show_message("Remover carta",
                              "Selecione uma carta do binder.")
            return
        self.show_message(
            "Confirmar remoção", f"Remover {card['nome']} do binder?",
            "warning", confirm=lambda: self._remove_card(str(card["id"])),
        )

    def _remove_card(self, card_id: str) -> None:
        self.binder = remover_carta(self.binder, card_id)
        self.selected_binder = None
        self.refresh_all()

    def refresh_all(self) -> None:
        records = self.binder.to_dict("records")
        self.binder_page.set_cards(records)
        stats = calcular_estatisticas(self.binder)
        self.total_count.configure(text=f"{stats['total']} carta(s)")
        self.total_value.configure(text=formatar_preco(stats["valor_total"]))
        expensive = stats["mais_cara"]
        metrics = [
            ("Quantidade", str(stats["total"])),
            ("Valor total", formatar_preco(stats["valor_total"])),
            ("Preço médio", formatar_preco(stats["preco_medio"])),
            ("Carta mais cara",
             f"{expensive['nome']} · {formatar_preco(expensive['preco'])}"
             if expensive else "Sem preço"),
        ]
        self.stats_page.set_metrics(metrics)
        figure = None if self.binder.empty else criar_figura_resumo(self.binder)
        self.stats_page.set_figure(figure)

    def show_progress(self) -> None:
        card = self.selected_binder
        if card is None:
            self.show_message("Progresso da coleção",
                              "Selecione uma carta da coleção desejada.")
            return
        set_id = id_colecao_da_carta(str(card["id"]))
        if not set_id:
            self.show_error(ValueError("Não foi possível identificar a coleção."))
            return
        self.configure(cursor="watch")
        self.dispatcher.run(
            lambda: self.client.buscar_colecao(set_id),
            lambda cards: self._open_progress(card, cards), self.show_error,
            lambda: self.configure(cursor=""),
        )

    def _open_progress(self, selected: dict[str, Any],
                       cards: list[dict[str, Any]]) -> None:
        collection = str(selected["colecao"])
        owned = set(self.binder[self.binder["colecao"] == collection]
                    ["id"].astype(str))
        missing = [card for card in cards
                   if str(card.get("id")) not in owned]
        window = ctk.CTkToplevel(self, fg_color=theme.BACKGROUND)
        window.title(f"Progresso — {collection}")
        window.geometry("650x570")
        window.transient(self)
        window.grab_set()
        percent = len(owned) / len(cards) * 100 if cards else 0
        ctk.CTkLabel(window, text=collection,
                     font=theme.font(22, "bold")).pack(anchor="w", padx=28,
                                                        pady=(28, 5))
        ctk.CTkLabel(
            window, text=f"{len(owned)} de {len(cards)} cartas ({percent:.1f}%)",
            text_color=theme.TEXT_SECONDARY,
        ).pack(anchor="w", padx=28)
        bar = ctk.CTkProgressBar(window, progress_color=theme.PRIMARY)
        bar.pack(fill="x", padx=28, pady=18)
        bar.set(percent / 100)
        text = ctk.CTkTextbox(window, fg_color=theme.CARD,
                              border_width=1, border_color=theme.BORDER,
                              font=("Consolas", 11))
        text.pack(fill="both", expand=True, padx=28, pady=(0, 28))
        content = "\n".join(
            f"#{card.get('number', '?')}  {card.get('name', 'Sem nome')}"
            for card in missing) or "Coleção completa!"
        text.insert("1.0", content)
        text.configure(state="disabled")

    def export_charts(self) -> None:
        if self.binder.empty:
            self.show_message("Exportar gráficos",
                              "Adicione cartas ao binder primeiro.")
            return
        paths = salvar_graficos(self.binder)
        self.show_message("Gráficos exportados",
                          f"{len(paths)} arquivo(s) salvo(s) em:\n{PASTA_GRAFICOS}",
                          "success")

    def show_error(self, error: Exception) -> None:
        self.show_message("Algo deu errado", str(error), "error")

    def show_message(self, title: str, message: str, kind: str = "info",
                     confirm: Any | None = None) -> None:
        colors = {"success": theme.SUCCESS, "error": theme.ERROR,
                  "warning": "#F59E0B", "info": theme.PRIMARY}
        dialog = ctk.CTkToplevel(self, fg_color=theme.BACKGROUND)
        dialog.title(title)
        dialog.geometry("440x230")
        dialog.resizable(False, False)
        dialog.transient(self)
        dialog.grab_set()
        card = ctk.CTkFrame(dialog, fg_color=theme.CARD,
                            border_width=1, border_color=theme.BORDER)
        card.pack(fill="both", expand=True, padx=18, pady=18)
        ctk.CTkLabel(card, text=title, anchor="w",
                     font=theme.font(18, "bold"),
                     text_color=colors[kind]).pack(fill="x", padx=22,
                                                   pady=(22, 8))
        ctk.CTkLabel(card, text=message, anchor="w", justify="left",
                     wraplength=350, text_color=theme.TEXT_SECONDARY).pack(
                         fill="x", padx=22)
        actions = ctk.CTkFrame(card, fg_color="transparent")
        actions.pack(side="bottom", fill="x", padx=22, pady=20)
        if confirm:
            ctk.CTkButton(actions, text="Cancelar", fg_color=theme.BORDER,
                          hover_color=theme.CARD_HOVER,
                          command=dialog.destroy).pack(side="right")

            def accept() -> None:
                dialog.destroy()
                confirm()
            ctk.CTkButton(actions, text="Confirmar", fg_color=colors[kind],
                          hover_color=theme.ERROR,
                          command=accept).pack(side="right", padx=8)
        else:
            ctk.CTkButton(actions, text="Entendi", fg_color=colors[kind],
                          hover_color=theme.PRIMARY_HOVER,
                          command=dialog.destroy).pack(side="right")
