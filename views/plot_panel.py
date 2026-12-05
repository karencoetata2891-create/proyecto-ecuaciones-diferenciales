# -*- coding: utf-8 -*-
import tkinter as tk
from typing import Optional, Tuple
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure
from models.ode_models import ODEResult
from .theme import ThemeManager


class PlotPanel(tk.Frame):
    """Panel derecho: fórmula LaTeX + tarjetas KPI + gráfica interactiva + evaluador puntual."""

    def __init__(self, parent, theme: ThemeManager, on_evaluate_point):
        super().__init__(parent)
        self.theme = theme
        self.on_evaluate_point = on_evaluate_point
        self._last_result: Optional[ODEResult] = None
        self._highlight_point: Optional[Tuple[float, float, str]] = None

        # 1. Tarjeta superior: Renderizado LaTeX
        self.latex_card = tk.Frame(self, highlightthickness=1)
        self.latex_card.pack(fill="x", pady=(0, 8))

        self.latex_title = tk.Label(
            self.latex_card, text="SOLUCIÓN SIMBÓLICA", font=("Segoe UI", 8, "bold")
        )
        self.latex_title.pack(anchor="w", padx=12, pady=(8, 2))

        self.latex_wrap = tk.Frame(self.latex_card, highlightthickness=1)
        self.latex_wrap.pack(fill="x", padx=12, pady=(0, 10))

        self.latex_fig = Figure(figsize=(6, 0.72), dpi=100)
        self.latex_ax = self.latex_fig.add_subplot(111)
        self.latex_ax.axis("off")
        self.latex_fig.subplots_adjust(left=0.01, right=0.99, top=0.95, bottom=0.05)

        self.latex_canvas = FigureCanvasTkAgg(self.latex_fig, master=self.latex_wrap)
        self.latex_canvas.get_tk_widget().pack(fill="x")

        # 2. Fila de 3 tarjetas KPI compactas
        self.kpi_row = tk.Frame(self)
        self.kpi_row.pack(fill="x", pady=(0, 8))
        for i in range(3):
            self.kpi_row.columnconfigure(i, weight=1)

        self.kpi_cards = []
        self.kpi_verify = self._make_kpi_card(self.kpi_row, 0, "VERIFICACIÓN EDO", "—")
        self.kpi_precision = self._make_kpi_card(self.kpi_row, 1, "PRECISIÓN NUMÉRICA", "—")
        self.kpi_points = self._make_kpi_card(self.kpi_row, 2, "CURVAS GRAFICADAS", "—")

        # 3. Tarjeta principal de Gráfica + Evaluador Puntual
        self.plot_card = tk.Frame(self, highlightthickness=1)
        self.plot_card.pack(fill="both", expand=True)

        header_bar = tk.Frame(self.plot_card)
        header_bar.pack(fill="x", padx=12, pady=(8, 4))
        self.plot_header_bar = header_bar

        self.plot_title = tk.Label(
            header_bar, text="CAMPO DE DIRECCIONES Y CURVAS SOLUCIÓN", font=("Segoe UI", 8, "bold")
        )
        self.plot_title.pack(side="left")

        # Evaluador puntual interactivo en la esquina derecha
        eval_box = tk.Frame(header_bar)
        eval_box.pack(side="right")
        self.eval_box = eval_box

        self.lbl_eval = tk.Label(eval_box, text="Evaluar en x =", font=("Segoe UI", 8, "bold"))
        self.lbl_eval.pack(side="left", padx=(0, 4))

        self.entry_eval_x = tk.Entry(eval_box, width=7, font=("Segoe UI", 9), relief="flat", highlightthickness=1, bd=3)
        self.entry_eval_x.pack(side="left", padx=(0, 4))
        self.entry_eval_x.bind("<Return>", lambda e: self._trigger_eval())

        self.btn_eval = tk.Button(
            eval_box, text="Calcular", command=self._trigger_eval,
            font=("Segoe UI", 8, "bold"), fg="#ffffff", relief="flat", bd=0, padx=8, pady=3, cursor="hand2"
        )
        self.btn_eval.pack(side="left", padx=(0, 6))

        self.lbl_eval_res = tk.Label(eval_box, text="", font=("Segoe UI", 9, "bold"))
        self.lbl_eval_res.pack(side="left")

        self.canvas_frame = tk.Frame(self.plot_card)
        self.canvas_frame.pack(fill="both", expand=True, padx=12, pady=(0, 10))

        self.fig = Figure(figsize=(6, 5), dpi=100)
        self.ax = self.fig.add_subplot(111)

        self.canvas = FigureCanvasTkAgg(self.fig, master=self.canvas_frame)
        self.canvas.draw()

        self.toolbar = NavigationToolbar2Tk(self.canvas, self.canvas_frame)
        self.toolbar.update()
        self.canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        self.apply_theme()
        self.clear()

    def _make_kpi_card(self, parent, col: int, title: str, value: str) -> tk.Label:
        padx = (0, 5) if col == 0 else ((5, 0) if col == 2 else 5)
        card = tk.Frame(parent, highlightthickness=1)
        card.grid(row=0, column=col, sticky="nsew", padx=padx)
        lbl_t = tk.Label(card, text=title, font=("Segoe UI", 7, "bold"))
        lbl_t.pack(anchor="w", padx=10, pady=(6, 1))
        lbl_v = tk.Label(card, text=value, font=("Segoe UI", 10, "bold"))
        lbl_v.pack(anchor="w", padx=10, pady=(0, 6))
        self.kpi_cards.append((card, lbl_t, lbl_v))
        return lbl_v

    def apply_theme(self) -> None:
        c = self.theme.colors
        self.configure(bg=c["bg_main"])
        self.latex_card.configure(bg=c["bg_card"], highlightbackground=c["border"])
        self.latex_title.configure(bg=c["bg_card"], fg=c["text_muted"])
        self.latex_wrap.configure(bg=c["bg_surface"], highlightbackground=c["border"])
        self.latex_fig.set_facecolor(c["bg_surface"])

        self.kpi_row.configure(bg=c["bg_main"])
        for card, lbl_t, lbl_v in self.kpi_cards:
            card.configure(bg=c["bg_card"], highlightbackground=c["border"])
            lbl_t.configure(bg=c["bg_card"], fg=c["text_muted"])
            lbl_v.configure(bg=c["bg_card"], fg=c["text_primary"])

        self.plot_card.configure(bg=c["bg_card"], highlightbackground=c["border"])
        self.plot_header_bar.configure(bg=c["bg_card"])
        self.plot_title.configure(bg=c["bg_card"], fg=c["text_muted"])
        self.eval_box.configure(bg=c["bg_card"])
        self.lbl_eval.configure(bg=c["bg_card"], fg=c["text_secondary"])
        self.lbl_eval_res.configure(bg=c["bg_card"], fg=c["success"])
        self.entry_eval_x.configure(
            bg=c["bg_input"],
            fg=c["text_primary"],
            insertbackground=c["accent"],
            highlightbackground=c["border"],
            highlightcolor=c["accent"],
        )
        self.btn_eval.configure(bg=c["accent"], activebackground=c["accent_hover"])

        self.canvas_frame.configure(bg=c["bg_card"])
        self.fig.set_facecolor(c["bg_card"])
        self.toolbar.config(background=c["bg_card"])
        self.toolbar._message_label.config(background=c["bg_card"], foreground=c["text_muted"])
        for btn in self.toolbar.winfo_children():
            if isinstance(btn, (tk.Button, tk.Checkbutton)):
                btn.config(background=c["bg_card"], relief="flat")

        if self._last_result is not None:
            self.render_result(self._last_result, keep_highlight=True)
        else:
            self._style_axes("Campo de Direcciones y Curva Solución")
            self._render_latex_placeholder("Resuelva una ecuación para visualizar la fórmula aquí")
            self.canvas.draw()

    def _style_axes(self, title: str) -> None:
        c = self.theme.colors
        self.ax.set_facecolor(c["bg_surface"])
        self.ax.set_title(title, pad=10, fontweight="bold", color=c["text_primary"], fontsize=11)
        self.ax.tick_params(colors=c["text_muted"], labelsize=9)
        for spine in self.ax.spines.values():
            spine.set_color(c["border"])
        self.ax.grid(True, linestyle="--", alpha=0.35, color=c["border"])

    def _render_latex_placeholder(self, text: str) -> None:
        c = self.theme.colors
        self.latex_ax.clear()
        self.latex_ax.axis("off")
        self.latex_ax.text(
            0.5, 0.5, text, ha="center", va="center", fontsize=10, color=c["text_muted"], family="Segoe UI"
        )
        self.latex_canvas.draw()

    def render_latex(self, latex_str: str) -> None:
        c = self.theme.colors
        if not latex_str:
            self._render_latex_placeholder("Sin fórmula analítica cerrada (solo aproximación numérica)")
            return

        self.latex_ax.clear()
        self.latex_ax.axis("off")
        try:
            fontsize = 13 if len(latex_str) < 55 else (11 if len(latex_str) < 95 else 9)
            self.latex_ax.text(
                0.5, 0.5, f"${latex_str}$", ha="center", va="center", fontsize=fontsize, color=c["text_primary"]
            )
            self.latex_canvas.draw()
        except Exception:
            self._render_latex_placeholder(latex_str[:90])

    def clear(self) -> None:
        self._last_result = None
        self._highlight_point = None
        self.lbl_eval_res.config(text="")
        self.kpi_verify.config(text="—")
        self.kpi_precision.config(text="—")
        self.kpi_points.config(text="—")
        self.ax.clear()
        self._style_axes("Campo de Direcciones y Curva Solución")
        self.canvas.draw()
        self._render_latex_placeholder("Resuelva una ecuación para visualizar la fórmula aquí")

    def _trigger_eval(self) -> None:
        raw = self.entry_eval_x.get().strip()
        if not raw:
            return
        self.on_evaluate_point(raw)

    def show_evaluated_point(self, x_val: float, y_val: float, source_note: str) -> None:
        if self._last_result is None:
            return
        dep_name = self._last_result.v_dep.name if self._last_result.v_dep is not None else "y"
        self.lbl_eval_res.config(text=f"→ {dep_name}({x_val:g}) = {y_val:.5f}")
        self._highlight_point = (x_val, y_val, f"{dep_name}({x_val:g}) = {y_val:.4f}")
        self.render_result(self._last_result, keep_highlight=True)

    def render_result(self, result: ODEResult, keep_highlight: bool = False) -> None:
        c = self.theme.colors
        self._last_result = result
        if not keep_highlight:
            self._highlight_point = None
            self.lbl_eval_res.config(text="")

        indep_name = result.v_indep.name if result.v_indep is not None else "x"
        self.lbl_eval.config(text=f"Evaluar en {indep_name} =")

        # Actualizar KPIs
        self.kpi_verify.config(
            text=result.verification_status,
            fg=c["success"] if result.verification_ok else c["text_primary"],
        )

        num = result.numerical
        if num is not None and num.precision_pct is not None:
            self.kpi_precision.config(
                text=f"{num.precision_pct:.4f}% (dif. {num.max_error:.1e})",
                fg=c["success"],
            )
        elif num is not None:
            self.kpi_precision.config(text="RK45 (50 pasos)", fg=c["curve"])
        else:
            self.kpi_precision.config(text="No aplica", fg=c["text_muted"])

        if num is not None:
            total_curves = 1 + len(num.family_curves)
            self.kpi_points.config(
                text=f"{total_curves} curva{'s' if total_curves > 1 else ''}",
                fg=c["text_primary"],
            )
        else:
            self.kpi_points.config(text="0 curvas", fg=c["text_muted"])

        self.render_latex(result.latex_solution)
        self.ax.clear()
        self._style_axes("Campo de Direcciones y Curvas Solución")

        if num is None:
            self.canvas.draw()
            return

        # 1. Campo de direcciones
        if num.quiver_data is not None:
            X, Y, U, V = num.quiver_data
            self.ax.quiver(
                X, Y, U, V,
                color=c["quiver"], alpha=0.8, pivot="middle",
                headwidth=0, headlength=0, headaxislength=0,
            )

        # 2. Familia de curvas adicionales
        family_palette = ["#8b5cf6", "#ec4899", "#14b8a6", "#f97316", "#6366f1"]
        for idx, fc in enumerate(num.family_curves):
            col = family_palette[idx % len(family_palette)]
            self.ax.plot(
                fc.t, fc.y_num,
                color=col, linewidth=1.6, alpha=0.75, linestyle="-.",
                label=fc.label,
            )

        # 3. Solución analítica exacta
        if num.y_analytical is not None:
            self.ax.plot(
                num.t, num.y_analytical,
                color=c["exact"], linewidth=2.8, alpha=0.92,
                label="Solución Analítica (NumPy)",
            )

        # 4. Solución numérica principal RK45
        self.ax.plot(
            num.t, num.y_num,
            color=c["curve"],
            linewidth=2.0,
            linestyle="--" if num.y_analytical is not None else "-",
            marker="o",
            markersize=3.8,
            markerfacecolor=c["bg_surface"],
            markeredgecolor=c["curve"],
            label="Solución Numérica (RK45)",
        )

        # 5. Punto evaluado por el usuario
        if self._highlight_point is not None:
            px, py, plabel = self._highlight_point
            self.ax.scatter([px], [py], color="#ef4444", s=65, zorder=6, edgecolors="#ffffff", linewidth=1.5)
            self.ax.annotate(
                plabel,
                xy=(px, py),
                xytext=(8, 8),
                textcoords="offset points",
                fontsize=8.5,
                fontweight="bold",
                color=c["text_primary"],
                bbox=dict(boxstyle="round,pad=0.3", fc=c["bg_card"], ec="#ef4444", lw=1),
            )

        if num.x_limits:
            self.ax.set_xlim(*num.x_limits)
        if num.y_limits:
            self.ax.set_ylim(*num.y_limits)

        self.ax.axhline(0, color=c["text_muted"], linewidth=0.9, alpha=0.45)
        self.ax.axvline(0, color=c["text_muted"], linewidth=0.9, alpha=0.45)

        if result.v_indep is not None:
            self.ax.set_xlabel(result.v_indep.name, loc="right", style="italic", fontweight="bold", color=c["text_primary"])
        if result.v_dep is not None:
            self.ax.set_ylabel(result.v_dep.name, loc="top", style="italic", fontweight="bold", color=c["text_primary"])

        legend = self.ax.legend(loc="best", fontsize=8.5, facecolor=c["bg_card"], edgecolor=c["border"])
        for text in legend.get_texts():
            text.set_color(c["text_primary"])

        self.canvas.draw()
