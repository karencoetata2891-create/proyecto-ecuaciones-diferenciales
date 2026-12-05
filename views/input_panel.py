# -*- coding: utf-8 -*-
import tkinter as tk
from tkinter import ttk
from models.ode_models import ODERequest
from services.presets_service import METHODS, get_presets_for_method
from .theme import ThemeManager


class InputPanel(tk.Frame):
    """Panel izquierdo superior: variables, PVI, familia de curvas, método, presets y botones."""

    def __init__(self, parent, theme: ThemeManager, on_solve, on_plot, on_clear, on_save_log, on_export_csv):
        super().__init__(parent)
        self.theme = theme
        self._current_presets = []
        self._cards = []
        self._labels = []
        self._entries = []
        self._neutral_buttons = []

        # Fila superior: 2 tarjetas
        self.top_cards = tk.Frame(self)
        self.top_cards.pack(fill="x", pady=(0, 8))
        self.top_cards.columnconfigure(0, weight=1)
        self.top_cards.columnconfigure(1, weight=1)

        # 1. Variables Simbólicas
        var_card, var_body = self._make_card(self.top_cards, "1. VARIABLES SIMBÓLICAS")
        var_card.grid(row=0, column=0, sticky="nsew", padx=(0, 5))
        var_body.columnconfigure(1, weight=1)

        self._make_label(var_body, "Independiente:").grid(row=0, column=0, sticky="w", pady=3)
        self.entry_var_indep = self._make_entry(var_body, width=8)
        self.entry_var_indep.insert(0, "x")
        self.entry_var_indep.grid(row=0, column=1, padx=(8, 0), pady=3, sticky="e")

        self._make_label(var_body, "Dependiente:").grid(row=1, column=0, sticky="w", pady=3)
        self.entry_var_dep = self._make_entry(var_body, width=8)
        self.entry_var_dep.insert(0, "y")
        self.entry_var_dep.grid(row=1, column=1, padx=(8, 0), pady=3, sticky="e")

        self.entry_var_indep.bind("<KeyRelease>", self._update_labels_only)
        self.entry_var_dep.bind("<KeyRelease>", self._update_labels_only)

        # 2. Condición Inicial y Rango
        init_card, init_body = self._make_card(self.top_cards, "2. CONDICIÓN INICIAL Y RANGO")
        init_card.grid(row=0, column=1, sticky="nsew", padx=(5, 0))

        self._make_label(init_body, "x0:").grid(row=0, column=0, sticky="w", pady=3)
        self.entry_x0 = self._make_entry(init_body, width=7)
        self.entry_x0.insert(0, "0")
        self.entry_x0.grid(row=0, column=1, padx=(4, 10), pady=3)

        self._make_label(init_body, "y0:").grid(row=0, column=2, sticky="w", pady=3)
        self.entry_y0 = self._make_entry(init_body, width=7)
        self.entry_y0.insert(0, "1")
        self.entry_y0.grid(row=0, column=3, padx=(4, 0), pady=3)

        self._make_label(init_body, "x_final:").grid(row=1, column=0, sticky="w", pady=3)
        self.entry_xf = self._make_entry(init_body, width=7)
        self.entry_xf.insert(0, "5")
        self.entry_xf.grid(row=1, column=1, padx=(4, 10), pady=3)

        self._make_label(init_body, "Familia y0:").grid(row=1, column=2, sticky="w", pady=3)
        self.entry_family = self._make_entry(init_body, width=10)
        self.entry_family.grid(row=1, column=3, padx=(4, 0), pady=3, sticky="ew")

        # 3. Método, Ejemplos y Entradas
        eq_card, eq_body = self._make_card(self, "3. MÉTODO, EJEMPLOS (DENNIS G. ZILL) Y ECUACIÓN")
        eq_card.pack(fill="x", pady=(0, 8))
        eq_body.columnconfigure(1, weight=1)

        self._make_label(eq_body, "Método:").grid(row=0, column=0, sticky="w", pady=4, padx=(0, 10))
        self.combo_metodo = ttk.Combobox(
            eq_body, values=METHODS, state="readonly", style="App.TCombobox", font=("Segoe UI", 9)
        )
        self.combo_metodo.grid(row=0, column=1, sticky="ew", pady=4)
        self.combo_metodo.current(0)
        self.combo_metodo.bind("<<ComboboxSelected>>", self._on_method_change)

        self._make_label(eq_body, "Ejemplo:").grid(row=1, column=0, sticky="w", pady=4, padx=(0, 10))
        self.combo_preset = ttk.Combobox(
            eq_body, values=[], state="readonly", style="App.TCombobox", font=("Segoe UI", 9)
        )
        self.combo_preset.grid(row=1, column=1, sticky="ew", pady=4)
        self.combo_preset.bind("<<ComboboxSelected>>", self._on_preset_change)

        self.lbl_1 = self._make_label(eq_body, "g(x):")
        self.lbl_1.grid(row=2, column=0, sticky="w", pady=4, padx=(0, 10))
        self.entry_1 = self._make_entry(eq_body)
        self.entry_1.grid(row=2, column=1, sticky="ew", pady=4)

        self.lbl_2 = self._make_label(eq_body, "h(y):")
        self.lbl_2.grid(row=3, column=0, sticky="w", pady=4, padx=(0, 10))
        self.entry_2 = self._make_entry(eq_body)
        self.entry_2.grid(row=3, column=1, sticky="ew", pady=4)

        # 4. Botones
        self.btn_frame = tk.Frame(self)
        self.btn_frame.pack(fill="x", pady=(0, 8))
        for i in range(5):
            self.btn_frame.columnconfigure(i, weight=1)

        self.btn_solve = self._make_action_btn(self.btn_frame, "▶ Resolver", on_solve)
        self.btn_solve.grid(row=0, column=0, sticky="ew", padx=(0, 4))

        self.btn_graficar = self._make_action_btn(self.btn_frame, "📈 Graficar", on_plot, state="disabled")
        self.btn_graficar.grid(row=0, column=1, sticky="ew", padx=4)

        self.btn_clear = self._make_neutral_btn(self.btn_frame, "🧹 Limpiar", on_clear)
        self.btn_clear.grid(row=0, column=2, sticky="ew", padx=4)

        self.btn_log = self._make_neutral_btn(self.btn_frame, "💾 Reporte", on_save_log)
        self.btn_log.grid(row=0, column=3, sticky="ew", padx=4)

        self.btn_csv = self._make_neutral_btn(self.btn_frame, "📊 CSV", on_export_csv, state="disabled")
        self.btn_csv.grid(row=0, column=4, sticky="ew", padx=(4, 0))

        self._on_method_change()
        self.apply_theme()

    def _make_card(self, parent, title: str):
        card = tk.Frame(parent, highlightthickness=1)
        lbl = tk.Label(card, text=title, font=("Segoe UI", 8, "bold"))
        lbl.pack(anchor="w", padx=12, pady=(8, 3))
        body = tk.Frame(card)
        body.pack(fill="x", padx=12, pady=(0, 10))
        self._cards.append((card, lbl, body))
        return card, body

    def _make_label(self, parent, text: str) -> tk.Label:
        lbl = tk.Label(parent, text=text, font=("Segoe UI", 9, "bold"))
        self._labels.append(lbl)
        return lbl

    def _make_entry(self, parent, width: int = 20) -> tk.Entry:
        ent = tk.Entry(parent, width=width, font=("Segoe UI", 10), relief="flat", highlightthickness=1, bd=4)
        self._entries.append(ent)
        return ent

    def _make_action_btn(self, parent, text: str, cmd, state="normal") -> tk.Button:
        btn = tk.Button(
            parent, text=text, command=cmd, font=("Segoe UI", 9, "bold"),
            fg="#ffffff", activeforeground="#ffffff", relief="flat", bd=0,
            padx=8, pady=8, cursor="hand2", state=state
        )
        return btn

    def _make_neutral_btn(self, parent, text: str, cmd, state="normal") -> tk.Button:
        btn = tk.Button(
            parent, text=text, command=cmd, font=("Segoe UI", 9, "bold"),
            relief="flat", bd=0, padx=8, pady=8, cursor="hand2", state=state
        )
        self._neutral_buttons.append(btn)
        return btn

    def apply_theme(self) -> None:
        c = self.theme.colors
        self.configure(bg=c["bg_main"])
        self.top_cards.configure(bg=c["bg_main"])
        self.btn_frame.configure(bg=c["bg_main"])

        for card, lbl, body in self._cards:
            card.configure(bg=c["bg_card"], highlightbackground=c["border"])
            lbl.configure(bg=c["bg_card"], fg=c["text_muted"])
            body.configure(bg=c["bg_card"])

        for lbl in self._labels:
            lbl.configure(bg=c["bg_card"], fg=c["text_primary"])

        for ent in self._entries:
            ent.configure(
                bg=c["bg_input"],
                fg=c["text_primary"],
                insertbackground=c["accent"],
                highlightbackground=c["border"],
                highlightcolor=c["accent"],
                disabledbackground=c["neutral"],
                disabledforeground=c["text_muted"],
            )

        self.btn_solve.configure(bg=c["accent"], activebackground=c["accent_hover"])
        self.btn_graficar.configure(
            bg=c["success"], activebackground=c["success_hover"], disabledforeground=c["text_muted"]
        )

        for btn in self._neutral_buttons:
            btn.configure(
                bg=c["neutral"],
                fg=c["neutral_fg"],
                activebackground=c["neutral_hover"],
                activeforeground=c["neutral_fg"],
                disabledforeground=c["text_muted"],
            )

    def _on_method_change(self, event=None):
        metodo = self.combo_metodo.get()
        self._current_presets = get_presets_for_method(metodo)
        names = [p["name"] for p in self._current_presets]
        self.combo_preset["values"] = names
        if names:
            self.combo_preset.current(0)
            self._apply_preset(self._current_presets[0])
        self._update_labels_only()

    def _on_preset_change(self, event=None):
        idx = self.combo_preset.current()
        if 0 <= idx < len(self._current_presets):
            self._apply_preset(self._current_presets[idx])
            self._update_labels_only()

    def _apply_preset(self, preset: dict):
        self.entry_var_indep.delete(0, tk.END)
        self.entry_var_indep.insert(0, preset["indep"])
        self.entry_var_dep.delete(0, tk.END)
        self.entry_var_dep.insert(0, preset["dep"])

        self.entry_1.delete(0, tk.END)
        self.entry_1.insert(0, preset["expr1"])

        self.entry_2.config(state="normal")
        self.entry_2.delete(0, tk.END)
        self.entry_2.insert(0, preset["expr2"])

        self.entry_x0.delete(0, tk.END)
        self.entry_x0.insert(0, preset["x0"])
        self.entry_y0.delete(0, tk.END)
        self.entry_y0.insert(0, preset["y0"])
        self.entry_xf.delete(0, tk.END)
        self.entry_xf.insert(0, preset["xf"])

        self.entry_family.delete(0, tk.END)
        self.entry_family.insert(0, preset.get("family", ""))

    def _update_labels_only(self, event=None):
        metodo = self.combo_metodo.get()
        ind = self.entry_var_indep.get().strip() or "x"
        dep = self.entry_var_dep.get().strip() or "y"

        if "Factor integrante" in metodo and "no exacta" not in metodo:
            self.lbl_1.config(text=f"P({ind}):")
            self.lbl_2.config(text="(No requerido):")
            self.entry_2.config(state="disabled")
        else:
            self.entry_2.config(state="normal")
            if "separable" in metodo:
                self.lbl_1.config(text=f"g({ind}):")
                self.lbl_2.config(text=f"h({dep}):")
            elif "lineal" in metodo:
                self.lbl_1.config(text=f"P({ind}):")
                self.lbl_2.config(text=f"Q({ind}):")
            elif "Logístico" in metodo:
                self.lbl_1.config(text="Parámetro r:")
                self.lbl_2.config(text="Capacidad K:")
            else:
                self.lbl_1.config(text=f"M({ind},{dep}):")
                self.lbl_2.config(text=f"N({ind},{dep}):")

    def build_request(self) -> ODERequest:
        return ODERequest(
            method=self.combo_metodo.get(),
            expr1=self.entry_1.get().strip(),
            expr2=self.entry_2.get().strip(),
            var_indep=self.entry_var_indep.get().strip() or "x",
            var_dep=self.entry_var_dep.get().strip() or "y",
            x0=float(self.entry_x0.get()),
            y0=float(self.entry_y0.get()),
            xf=float(self.entry_xf.get()),
            family_y0_raw=self.entry_family.get().strip(),
        )

    def get_plot_params(self):
        return (
            float(self.entry_x0.get()),
            float(self.entry_y0.get()),
            float(self.entry_xf.get()),
            self.entry_family.get().strip(),
        )

    def set_actions_state(self, can_plot: bool, can_export_csv: bool):
        self.btn_graficar.config(state="normal" if can_plot else "disabled")
        self.btn_csv.config(state="normal" if can_export_csv else "disabled")
