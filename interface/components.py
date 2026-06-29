from __future__ import annotations

import warnings
from collections.abc import Callable
from typing import Any

import customtkinter as ctk

from binder import formatar_preco
from . import theme


class PageTitle(ctk.CTkFrame):
    def __init__(self, master: Any, title: str, subtitle: str) -> None:
        super().__init__(master, fg_color="transparent")
        eyebrow = ctk.CTkFrame(self, width=38, height=4,
                               fg_color=theme.PRIMARY, corner_radius=2)
        eyebrow.pack(anchor="w", pady=(0, 10))
        eyebrow.pack_propagate(False)
        ctk.CTkLabel(self, text=title, font=theme.font(30, "bold"),
                     text_color=theme.TEXT).pack(anchor="w")
        ctk.CTkLabel(self, text=subtitle, font=theme.font(12),
                     text_color=theme.TEXT_SECONDARY).pack(anchor="w", pady=(3, 0))


class CardList(ctk.CTkScrollableFrame):
    """Lista de cartas em cards selecionáveis, sem Treeview."""

    def __init__(self, master: Any,
                 on_select: Callable[[dict[str, Any]], None]) -> None:
        super().__init__(master, fg_color="transparent",
                         scrollbar_button_color=theme.BORDER,
                         scrollbar_button_hover_color=theme.PRIMARY)
        self.on_select = on_select
        self.cards: list[ctk.CTkFrame] = []
        self.items: list[dict[str, Any]] = []
        self.selected: int | None = None

    def set_items(self, items: list[dict[str, Any]]) -> None:
        for child in self.winfo_children():
            child.destroy()
        self.cards.clear()
        self.items = items
        self.selected = None
        if not items:
            ctk.CTkLabel(self, text="Nenhuma carta para exibir.",
                         text_color=theme.TEXT_SECONDARY,
                         font=theme.font(12)).pack(pady=40)
            return
        for index, item in enumerate(items):
            card = self._make_card(index, item)
            card.pack(fill="x", pady=(0, 8))
            self.cards.append(card)
        self.select(0)

    def _make_card(self, index: int,
                   item: dict[str, Any]) -> ctk.CTkFrame:
        card = ctk.CTkFrame(self, fg_color=theme.CARD,
                            corner_radius=theme.RADIUS, border_width=1,
                            border_color=theme.BORDER, cursor="hand2")
        number = ctk.CTkLabel(
            card, text=f"{index + 1:02}", width=40, height=40,
            fg_color=theme.SURFACE_LIGHT, corner_radius=8,
            text_color=theme.TEXT_SECONDARY, font=theme.font(10, "bold"),
        )
        number.pack(side="left", padx=(12, 0), pady=12)
        left = ctk.CTkFrame(card, fg_color="transparent")
        left.pack(side="left", fill="both", expand=True, padx=12, pady=12)
        name = ctk.CTkLabel(left, text=str(item["nome"]), anchor="w",
                            font=theme.font(14, "bold"))
        name.pack(fill="x")
        meta = ctk.CTkFrame(left, fg_color="transparent")
        meta.pack(fill="x", pady=(5, 0))
        detail = ctk.CTkLabel(meta, text=str(item["colecao"]), anchor="w",
                              font=theme.font(10),
                              text_color=theme.TEXT_SECONDARY)
        detail.pack(side="left")
        rarity = ctk.CTkLabel(
            meta, text=f"  {item['raridade']}  ", height=22,
            fg_color=theme.SURFACE_LIGHT, corner_radius=6,
            font=theme.font(9, "bold"), text_color=theme.ACCENT_BLUE,
        )
        rarity.pack(side="left", padx=10)
        price = ctk.CTkLabel(card,
                             text=formatar_preco(item["preco_mercado"]),
                             font=theme.font(12, "bold"),
                             text_color=theme.PRIMARY)
        price.pack(side="right", padx=16)
        for widget in (card, number, left, name, meta, detail, rarity, price):
            widget.bind("<Button-1>", lambda _e, i=index: self.select(i))
            widget.bind("<Enter>", lambda _e, c=card: self._hover(c, True))
            widget.bind("<Leave>", lambda _e, c=card: self._hover(c, False))
        return card

    def _hover(self, card: ctk.CTkFrame, entering: bool) -> None:
        index = self.cards.index(card)
        if index != self.selected:
            card.configure(fg_color=theme.CARD_HOVER if entering else theme.CARD)

    def select(self, index: int) -> None:
        if not 0 <= index < len(self.items):
            return
        if self.selected is not None and self.selected < len(self.cards):
            self.cards[self.selected].configure(
                fg_color=theme.CARD, border_color=theme.BORDER)
        self.selected = index
        self.cards[index].configure(fg_color=theme.CARD_HOVER,
                                    border_color=theme.PRIMARY)
        self.on_select(self.items[index])

    def selected_item(self) -> dict[str, Any] | None:
        if self.selected is None:
            return None
        return self.items[self.selected]


class PreviewPanel(ctk.CTkFrame):
    def __init__(self, master: Any, button_text: str,
                 command: Callable[[], None],
                 button_color: str = theme.PRIMARY) -> None:
        super().__init__(master, width=330, fg_color=theme.CARD,
                         corner_radius=theme.RADIUS, border_width=1,
                         border_color=theme.BORDER)
        self._active_image: Any | None = None
        self.pack_propagate(False)
        ctk.CTkLabel(self, text="PREVIEW DA CARTA", anchor="w",
                     font=theme.font(9, "bold"),
                     text_color=theme.TEXT_SECONDARY).pack(fill="x", padx=24,
                                                           pady=(20, 10))
        image_shell = ctk.CTkFrame(self, fg_color=theme.SURFACE_LIGHT,
                                   corner_radius=14, border_width=1,
                                   border_color=theme.PRIMARY)
        image_shell.pack(padx=22)
        self.image = ctk.CTkLabel(
            image_shell, text="Selecione uma carta", width=260, height=350,
            fg_color=theme.SIDEBAR, corner_radius=11,
            text_color=theme.TEXT_SECONDARY, font=theme.font(12),
        )
        self.image.pack(padx=3, pady=3)
        self.name = ctk.CTkLabel(
            self, text="Nenhuma carta selecionada", anchor="w",
            wraplength=280, justify="left", font=theme.font(19, "bold"),
        )
        self.name.pack(fill="x", padx=24, pady=(16, 0))
        self.details = ctk.CTkLabel(
            self, text="", anchor="w", justify="left",
            text_color=theme.TEXT_SECONDARY, font=theme.font(11),
        )
        self.details.pack(fill="x", padx=24, pady=(8, 0))
        price_row = ctk.CTkFrame(self, fg_color=theme.SURFACE,
                                 corner_radius=9)
        price_row.pack(fill="x", padx=24, pady=(14, 10))
        ctk.CTkLabel(price_row, text="VALOR DE MERCADO", anchor="w",
                     text_color=theme.TEXT_SECONDARY,
                     font=theme.font(8, "bold")).pack(fill="x", padx=12,
                                                       pady=(8, 0))
        self.price = ctk.CTkLabel(price_row, text="", anchor="w",
                                  text_color=theme.PRIMARY,
                                  font=theme.font(18, "bold"))
        self.price.pack(fill="x", padx=12, pady=(0, 8))
        self.action = ctk.CTkButton(
            self, text=button_text, command=command, cursor="hand2",
            fg_color=button_color, hover_color=theme.PRIMARY_HOVER,
            font=theme.font(12, "bold"), height=42,
        )
        self.action.pack(fill="x", padx=24, pady=(0, 24), side="bottom")

    def show(self, card: dict[str, Any]) -> None:
        self.name.configure(text=str(card["nome"]))
        self.details.configure(
            text=f"{card['colecao']}\n{card['raridade']}\nTipos: {card['tipos']}")
        self.price.configure(text=formatar_preco(card["preco_mercado"]))
        self._clear_image()
        self.image.configure(image=None, text="◌\nCarregando imagem...",
                             font=theme.font(11, "bold"))

    def set_image(self, image: Any) -> None:
        """Aplica uma imagem Tk já vinculada ao interpretador desta janela."""
        # PhotoImage é usado deliberadamente: CTkImage não permite informar o
        # interpretador Tk e pode criar a imagem na janela errada.
        with warnings.catch_warnings():
            warnings.filterwarnings(
                "ignore", message="CTkLabel Warning: Given image is not CTkImage"
            )
            self.image.configure(image=image, text="")
        # A referência anterior só pode ser liberada depois de o Tcl concluir
        # a configuração do label; caso contrário surge "pyimageX doesn't exist".
        self._active_image = image

    def image_error(self) -> None:
        self._clear_image()
        self.image.configure(image=None, text="Imagem não disponível")

    def _clear_image(self) -> None:
        """Remove também a referência mantida pelo label Tk interno."""
        # CustomTkinter 5.2 não limpa o tk.Label ao receber image=None.
        # A imagem precisa permanecer viva até esta chamada terminar.
        self.image._label.configure(image="")
        self.image.configure(image=None)
        self._active_image = None


class MetricCard(ctk.CTkFrame):
    def __init__(self, master: Any, title: str, value: str) -> None:
        super().__init__(master, fg_color=theme.CARD,
                         corner_radius=theme.RADIUS, border_width=1,
                         border_color=theme.BORDER)
        accent = ctk.CTkFrame(self, width=4, fg_color=theme.PRIMARY,
                              corner_radius=2)
        accent.pack(side="left", fill="y", padx=(0, 4), pady=12)
        ctk.CTkLabel(self, text=title, anchor="w",
                     text_color=theme.TEXT_SECONDARY,
                     font=theme.font(10)).pack(fill="x", padx=12,
                                               pady=(14, 3))
        ctk.CTkLabel(self, text=value, anchor="w",
                     font=theme.font(16, "bold"),
                     wraplength=240).pack(fill="x", padx=12,
                                          pady=(0, 14))
