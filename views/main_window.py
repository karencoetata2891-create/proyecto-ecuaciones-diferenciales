# -*- coding: utf-8 -*-
import tkinter as tk
from tkinter import messagebox, filedialog
from controllers.ode_controller import ODEController
from .theme import ThemeManager
from .input_panel import InputPanel
from .results_panel import ResultsPanel
from .plot_panel import PlotPanel


class MainWindow(tk.Tk):
    """Ventana principal con soporte para Tema Claro / Oscuro y arquitectura modular limpia."""

    def __init__(self, controller: ODEController):
        super().__init__()
        self.controller = controller
        self.theme = ThemeManager(initial="light")

        self.title("Solucionador de EDOs de Primer Orden")
        self.geometry("1380x870")
        self.minsize(1120, 730)

        self.theme.apply_ttk(self)
        self._build_header()
        self._build_body()
        self._apply_theme_all()

    def _build_header(self) -> None:
        self.header = tk.Frame(self, height=54, highlightthickness=1)
        self.header.pack(fill="x", padx=14, pady=(14, 6))
        self.header.pack_propagate(False)

        self.lbl_title = tk.Label(
            self.header,
            text="SOLUCIONADOR DE ECUACIONES DIFERENCIALES",
            font=("Segoe UI", 13, "bold"),
        )
        self.lbl_title.pack(side="left", padx=16)

        self.lbl_subtitle = tk.Label(
            self.header,
            text="SymPy  •  NumPy  •  SciPy (RK45)  •  Dennis G. Zill",
            font=("Segoe UI", 9),
        )
        self.lbl_subtitle.pack(side="left")

        self.btn_theme = tk.Button(
            self.header,
            text="🌙 Modo Oscuro",
            command=self._toggle_theme,
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            bd=0,
            padx=12,
            pady=5,
            cursor="hand2",
        )
        self.btn_theme.pack(side="right", padx=16)

    def _build_body(self) -> None:
        self.paned = tk.PanedWindow(self, orient=tk.HORIZONTAL, sashwidth=6, sashrelief="flat", bd=0)
        self.paned.pack(fill=tk.BOTH, expand=True, padx=14, pady=(6, 14))

        self.left_container = tk.Frame(self.paned)
        self.right_container = tk.Frame(self.paned)
        self.paned.add(self.left_container, minsize=510, width=575)
        self.paned.add(self.right_container, minsize=520)

        self.input_panel = InputPanel(
            self.left_container,
            theme=self.theme,
            on_solve=self._handle_solve,
            on_plot=self._handle_replot,
            on_clear=self._handle_clear,
            on_save_log=self._handle_save_log,
            on_export_csv=self._handle_export_csv,
        )
        self.input_panel.pack(fill="x")

        self.results_panel = ResultsPanel(self.left_container, theme=self.theme)
        self.results_panel.pack(fill="both", expand=True)

        self.plot_panel = PlotPanel(
            self.right_container,
            theme=self.theme,
            on_evaluate_point=self._handle_evaluate_point,
        )
        self.plot_panel.pack(fill="both", expand=True)

    def _toggle_theme(self) -> None:
        mode = self.theme.toggle()
        self.btn_theme.config(text="☀️ Modo Claro" if mode == "dark" else "🌙 Modo Oscuro")
        self.theme.apply_ttk(self)
        self._apply_theme_all()

    def _apply_theme_all(self) -> None:
        c = self.theme.colors
        self.configure(bg=c["bg_main"])
        self.header.configure(bg=c["bg_card"], highlightbackground=c["border"])
        self.lbl_title.configure(bg=c["bg_card"], fg=c["text_primary"])
        self.lbl_subtitle.configure(bg=c["bg_card"], fg=c["accent"])
        self.btn_theme.configure(
            bg=c["neutral"],
            fg=c["neutral_fg"],
            activebackground=c["neutral_hover"],
            activeforeground=c["neutral_fg"],
        )
        self.paned.configure(bg=c["bg_main"])
        self.left_container.configure(bg=c["bg_main"])
        self.right_container.configure(bg=c["bg_main"])

        self.input_panel.apply_theme()
        self.results_panel.apply_theme()
        self.plot_panel.apply_theme()

    def _handle_solve(self) -> None:
        try:
            req = self.input_panel.build_request()
        except ValueError:
            messagebox.showerror("Error de datos", "Verifique que x0, y0 y x_final sean números válidos.")
            return

        result = self.controller.solve(req)
        self.results_panel.render_result(result)

        if not result.success:
            self.plot_panel.clear()
            self.input_panel.set_actions_state(False, False)
            if result.error_message:
                messagebox.showerror("Error", result.error_message)
            return

        self.plot_panel.render_result(result)
        can_plot = result.dydx_expr is not None
        can_csv = result.numerical is not None
        self.input_panel.set_actions_state(can_plot, can_csv)

    def _handle_replot(self) -> None:
        try:
            x0, y0, xf, family_raw = self.input_panel.get_plot_params()
        except ValueError:
            messagebox.showerror("Error de datos", "Verifique que x0, y0 y x_final sean números válidos.")
            return

        result = self.controller.replot(x0, y0, xf, family_raw)
        if not result.success:
            messagebox.showerror("Error", result.error_message or "No se pudo graficar.")
            return

        self.results_panel.render_result(result)
        self.plot_panel.render_result(result)
        self.input_panel.set_actions_state(True, result.numerical is not None)

    def _handle_evaluate_point(self, raw_x: str) -> None:
        try:
            x_val = float(raw_x)
        except ValueError:
            messagebox.showerror("Punto inválido", "Ingrese un número válido para evaluar (ej: 2.5).")
            return

        try:
            y_val, note = self.controller.evaluate_at_point(x_val)
            self.plot_panel.show_evaluated_point(x_val, y_val, note)
        except Exception as exc:
            messagebox.showwarning("Evaluación puntual", str(exc))

    def _handle_clear(self) -> None:
        self.controller.last_result = None
        self.results_panel.clear()
        self.plot_panel.clear()
        self.input_panel.set_actions_state(False, False)

    def _handle_save_log(self) -> None:
        if self.controller.last_result is None:
            messagebox.showwarning("Vacío", "Primero resuelva una ecuación para guardar el reporte.")
            return

        archivo = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Archivos de texto", "*.txt"), ("Todos los archivos", "*.*")],
            title="Guardar Reporte de Resolución",
        )
        if archivo:
            self.controller.export_log(archivo)
            messagebox.showinfo("Éxito", f"Reporte guardado en:\n{archivo}")

    def _handle_export_csv(self) -> None:
        archivo = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("Archivo CSV", "*.csv"), ("Todos los archivos", "*.*")],
            title="Exportar Tabla Numérica a CSV",
        )
        if archivo:
            try:
                self.controller.export_csv(archivo)
                messagebox.showinfo("Éxito", f"Tabla numérica exportada en:\n{archivo}")
            except Exception as exc:
                messagebox.showerror("Error", f"No se pudo exportar el CSV:\n{exc}")
