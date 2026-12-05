# -*- coding: utf-8 -*-
import tkinter as tk
from tkinter import ttk
from typing import Optional
from models.ode_models import ODEResult
from .theme import ThemeManager


class ResultsPanel(tk.Frame):
    """Panel inferior izquierdo con 2 pestañas limpias: 'Procedimiento' (tarjetas/pasos) y 'Tabla Numérica' (Treeview)."""

    def __init__(self, parent, theme: ThemeManager):
        super().__init__(parent)
        self.theme = theme
        self._last_result: Optional[ODEResult] = None

        self.card = tk.Frame(self, highlightthickness=1)
        self.card.pack(fill="both", expand=True)

        self.notebook = ttk.Notebook(self.card, style="App.TNotebook")
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)

        # ---- PESTAÑA 1: PROCEDIMIENTO PASO A PASO ----
        self.tab_steps = tk.Frame(self.notebook)
        self.notebook.add(self.tab_steps, text="  Procedimiento Paso a Paso  ")

        steps_wrap = tk.Frame(self.tab_steps, highlightthickness=1)
        steps_wrap.pack(fill="both", expand=True, pady=(6, 0))
        self.steps_wrap = steps_wrap

        self.steps_scroll = ttk.Scrollbar(steps_wrap, orient="vertical", style="App.Vertical.TScrollbar")
        self.steps_scroll.pack(side="right", fill="y")

        self.steps_text = tk.Text(
            steps_wrap,
            wrap="word",
            font=("Segoe UI", 10),
            relief="flat",
            bd=10,
            spacing1=3,
            spacing2=2,
            spacing3=6,
            yscrollcommand=self.steps_scroll.set,
            state="disabled",
        )
        self.steps_text.pack(side="left", fill="both", expand=True)
        self.steps_scroll.config(command=self.steps_text.yview)

        # ---- PESTAÑA 2: TABLA NUMÉRICA (TREEVIEW) ----
        self.tab_table = tk.Frame(self.notebook)
        self.notebook.add(self.tab_table, text="  Tabla Numérica (RK45)  ")

        self.table_banner = tk.Label(
            self.tab_table,
            text="Resuelva una ecuación para ver la tabla de valores numéricos.",
            font=("Segoe UI", 9, "bold"),
            anchor="w",
            padx=8,
            pady=6,
        )
        self.table_banner.pack(fill="x", pady=(6, 4))

        tree_wrap = tk.Frame(self.tab_table, highlightthickness=1)
        tree_wrap.pack(fill="both", expand=True)
        self.tree_wrap = tree_wrap

        self.tree_scroll = ttk.Scrollbar(tree_wrap, orient="vertical", style="App.Vertical.TScrollbar")
        self.tree_scroll.pack(side="right", fill="y")

        cols = ("paso", "x", "exacta", "rk45", "diff")
        self.tree = ttk.Treeview(
            tree_wrap,
            columns=cols,
            show="headings",
            style="App.Treeview",
            yscrollcommand=self.tree_scroll.set,
        )
        self.tree.pack(side="left", fill="both", expand=True)
        self.tree_scroll.config(command=self.tree.yview)

        self.tree.heading("paso", text="Paso")
        self.tree.heading("x", text="x")
        self.tree.heading("exacta", text="Solución Exacta")
        self.tree.heading("rk45", text="Aprox. RK45")
        self.tree.heading("diff", text="Diferencia Abs.")

        self.tree.column("paso", width=55, anchor="center")
        self.tree.column("x", width=95, anchor="e")
        self.tree.column("exacta", width=120, anchor="e")
        self.tree.column("rk45", width=120, anchor="e")
        self.tree.column("diff", width=115, anchor="e")

        self.apply_theme()
        self.clear()

    def apply_theme(self) -> None:
        c = self.theme.colors
        self.configure(bg=c["bg_main"])
        self.card.configure(bg=c["bg_card"], highlightbackground=c["border"])
        self.tab_steps.configure(bg=c["bg_card"])
        self.tab_table.configure(bg=c["bg_card"])
        self.steps_wrap.configure(bg=c["bg_surface"], highlightbackground=c["border"])
        self.tree_wrap.configure(bg=c["bg_surface"], highlightbackground=c["border"])
        self.table_banner.configure(bg=c["neutral"], fg=c["text_primary"])

        self.steps_text.configure(
            bg=c["bg_surface"],
            fg=c["text_primary"],
            insertbackground=c["accent"],
        )

        # Tags visuales limpios (sin estética de terminal)
        self.steps_text.tag_config(
            "badge_step",
            background=c["badge_step_bg"],
            foreground=c["badge_step_fg"],
            font=("Segoe UI", 8, "bold"),
        )
        self.steps_text.tag_config(
            "badge_math",
            background=c["badge_math_bg"],
            foreground=c["badge_math_fg"],
            font=("Segoe UI", 8, "bold"),
        )
        self.steps_text.tag_config(
            "badge_success",
            background=c["badge_ok_bg"],
            foreground=c["badge_ok_fg"],
            font=("Segoe UI", 8, "bold"),
        )
        self.steps_text.tag_config(
            "badge_warning",
            background=c["badge_warn_bg"],
            foreground=c["badge_warn_fg"],
            font=("Segoe UI", 8, "bold"),
        )
        self.steps_text.tag_config(
            "badge_info",
            background=c["neutral"],
            foreground=c["text_secondary"],
            font=("Segoe UI", 8, "bold"),
        )
        self.steps_text.tag_config("step_title", foreground=c["text_primary"], font=("Segoe UI", 10, "bold"))
        self.steps_text.tag_config("step_detail", foreground=c["text_secondary"], font=("Segoe UI", 10))
        self.steps_text.tag_config("step_result", foreground=c["success"], font=("Segoe UI", 10, "bold"))

        self.tree.tag_configure("even", background=c["row_even"], foreground=c["text_primary"])
        self.tree.tag_configure("odd", background=c["row_odd"], foreground=c["text_primary"])

        if self._last_result is not None:
            self.render_result(self._last_result)

    def clear(self) -> None:
        self._last_result = None
        self.steps_text.config(state="normal")
        self.steps_text.delete("1.0", tk.END)
        self.steps_text.insert(
            tk.END,
            "Seleccione un método o ejemplo arriba y presione 'Resolver' para visualizar el desarrollo matemático paso a paso.",
            "step_detail",
        )
        self.steps_text.config(state="disabled")

        for item in self.tree.get_children():
            self.tree.delete(item)
        self.table_banner.config(text="Sin datos numéricos calculados aún.")

    def render_result(self, result: ODEResult) -> None:
        self._last_result = result

        # 1. Renderizar pasos limpios
        self.steps_text.config(state="normal")
        self.steps_text.delete("1.0", tk.END)

        badge_map = {
            "step": "badge_step",
            "math": "badge_math",
            "success": "badge_success",
            "warning": "badge_warning",
            "info": "badge_info",
        }

        for s in result.steps:
            b_tag = badge_map.get(s.kind, "badge_step")
            self.steps_text.insert(tk.END, f" {s.badge.upper()} ", b_tag)
            self.steps_text.insert(tk.END, f"  {s.title}\n", "step_title")
            if s.detail:
                d_tag = "step_result" if s.kind == "success" else "step_detail"
                self.steps_text.insert(tk.END, f"{s.detail}\n", d_tag)

        self.steps_text.see("1.0")
        self.steps_text.config(state="disabled")

        # 2. Renderizar tabla numérica en Treeview
        for item in self.tree.get_children():
            self.tree.delete(item)

        indep_name = result.v_indep.name if result.v_indep is not None else "x"
        dep_name = result.v_dep.name if result.v_dep is not None else "y"
        self.tree.heading("x", text=indep_name)
        self.tree.heading("exacta", text=f"{dep_name} (Exacta)")
        self.tree.heading("rk45", text=f"{dep_name} (RK45)")

        num = result.numerical
        if num is None:
            self.table_banner.config(text="Este método no genera tabla numérica.")
            return

        has_exact = num.y_analytical is not None and num.abs_error is not None
        if has_exact:
            self.table_banner.config(
                text=f"Validación cruzada (50 puntos)  •  Precisión: {num.precision_pct:.4f}%  •  Diferencia máx.: {num.max_error:.2e}"
            )
        else:
            self.table_banner.config(
                text="Integración numérica RK45 (50 puntos)  •  Solución implícita sin forma explícita cerrada"
            )

        for i in range(len(num.t)):
            tag = "even" if i % 2 == 0 else "odd"
            if has_exact:
                vals = (
                    i,
                    f"{num.t[i]:.4f}",
                    f"{num.y_analytical[i]:.5f}",
                    f"{num.y_num[i]:.5f}",
                    f"{num.abs_error[i]:.2e}",
                )
            else:
                vals = (i, f"{num.t[i]:.4f}", "—", f"{num.y_num[i]:.5f}", "—")
            self.tree.insert("", tk.END, values=vals, tags=(tag,))
