from __future__ import annotations

from collections.abc import Callable
from typing import Any

import customtkinter as ctk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from . import theme
from .components import MetricCard, PageTitle


class EstatisticasPage(ctk.CTkFrame):
    def __init__(self, master: Any, on_export: Callable[[], None]) -> None:
        super().__init__(master, fg_color=theme.BACKGROUND)
        self.canvas: FigureCanvasTkAgg | None = None
        PageTitle(self, "Estatísticas",
                  "Uma visão rápida do valor e da composição do binder.").pack(
                      fill="x", padx=30, pady=(26, 18))
        self.metrics = ctk.CTkFrame(self, fg_color="transparent")
        self.metrics.pack(fill="x", padx=30)
        self.chart = ctk.CTkFrame(self, fg_color=theme.CARD,
                                  corner_radius=theme.RADIUS,
                                  border_width=1, border_color=theme.BORDER)
        self.chart.pack(fill="both", expand=True, padx=30, pady=16)
        ctk.CTkButton(
            self, text="Exportar gráficos em PNG", command=on_export,
            cursor="hand2", fg_color=theme.PRIMARY,
            hover_color=theme.PRIMARY_HOVER,
        ).pack(anchor="e", padx=30, pady=(0, 24))

    def set_metrics(self, metrics: list[tuple[str, str]]) -> None:
        for child in self.metrics.winfo_children():
            child.destroy()
        for column, (title, value) in enumerate(metrics):
            self.metrics.grid_columnconfigure(column, weight=1)
            card = MetricCard(self.metrics, title, value)
            card.grid(row=0, column=column, sticky="nsew",
                      padx=(0 if column == 0 else 6,
                            0 if column == len(metrics) - 1 else 6))

    def set_figure(self, figure: Any | None) -> None:
        for child in self.chart.winfo_children():
            child.destroy()
        self.canvas = None
        if figure is None:
            ctk.CTkLabel(
                self.chart, text="Adicione cartas para visualizar os gráficos.",
                text_color=theme.TEXT_SECONDARY,
                font=theme.font(12),
            ).pack(expand=True)
            return
        self.canvas = FigureCanvasTkAgg(figure, master=self.chart)
        self.canvas.draw()
        widget = self.canvas.get_tk_widget()
        widget.configure(bg=theme.CARD, highlightthickness=0)
        widget.pack(fill="both", expand=True, padx=8, pady=8)
