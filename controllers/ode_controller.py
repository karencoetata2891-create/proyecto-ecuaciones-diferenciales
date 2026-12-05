# -*- coding: utf-8 -*-
import re
import sympy as sp
from models.ode_models import ODERequest, ODEResult
from services.symbolic import (
    solve_separable,
    solve_linear,
    solve_integrating_factor,
    solve_exact,
    solve_non_exact,
    solve_logistic,
)
from services.numerical_service import run_numerical_analysis
from services.export_service import export_log_txt, export_numerical_csv


class ODEController:
    """Orquesta validación, resolución simbólica, análisis numérico, evaluación puntual y exportación."""

    def __init__(self):
        self.last_result: ODEResult | None = None

    def _validate_symbol_name(self, name: str, label: str) -> str:
        cleaned = name.strip()
        if not cleaned:
            raise ValueError(f"La {label} no puede estar vacía.")
        if not re.match(r"^[A-Za-z][A-Za-z0-9_]*$", cleaned):
            raise ValueError(f"Nombre inválido para {label}: '{cleaned}'. Use letras (ej: x, y, t, P).")
        return cleaned

    def solve(self, req: ODERequest) -> ODEResult:
        if not req.expr1.strip():
            return ODEResult(
                success=False,
                method=req.method,
                error_message="El campo principal de entrada está vacío.",
            )

        try:
            ind_str = self._validate_symbol_name(req.var_indep, "variable independiente")
            dep_str = self._validate_symbol_name(req.var_dep, "variable dependiente")
            if ind_str == dep_str:
                raise ValueError("La variable independiente y la dependiente deben ser diferentes.")

            v_indep, v_dep = sp.symbols(f"{ind_str} {dep_str}")
            metodo = req.method

            if "separable" in metodo:
                result = solve_separable(req.expr1, req.expr2, v_indep, v_dep, req.x0, req.y0)
            elif "lineal" in metodo:
                result = solve_linear(req.expr1, req.expr2, v_indep, v_dep, req.x0, req.y0)
            elif "Factor integrante" in metodo and "no exacta" not in metodo:
                result = solve_integrating_factor(req.expr1, v_indep, v_dep)
            elif "no exacta" in metodo:
                result = solve_non_exact(req.expr1, req.expr2, v_indep, v_dep, req.x0, req.y0)
            elif "exacta" in metodo:
                result = solve_exact(req.expr1, req.expr2, v_indep, v_dep, req.x0, req.y0)
            elif "Logístico" in metodo:
                result = solve_logistic(req.expr1, req.expr2, v_indep, v_dep, req.x0, req.y0)
            else:
                raise ValueError(f"Método no reconocido: {metodo}")

            if result.dydx_expr is not None:
                self._attach_numerical(result, req.x0, req.y0, req.xf, req.family_y0_raw)

            self.last_result = result
            return result

        except Exception as exc:
            err_res = ODEResult(
                success=False,
                method=req.method,
                error_message=str(exc),
            )
            err_res.add_step("Error", "No se pudo completar el cálculo", str(exc), "warning")
            self.last_result = None
            return err_res

    def replot(self, x0: float, y0: float, xf: float, family_y0_raw: str = "") -> ODEResult:
        if self.last_result is None or self.last_result.dydx_expr is None:
            return ODEResult(
                success=False,
                method="",
                error_message="Primero resuelva una ecuación diferencial graficable.",
            )

        # Limpiar pasos previos de aviso numérico
        self.last_result.steps = [s for s in self.last_result.steps if s.badge != "Numérico"]
        self._attach_numerical(self.last_result, x0, y0, xf, family_y0_raw)
        return self.last_result

    def evaluate_at_point(self, x_val: float) -> tuple[float, str]:
        """Evalúa y(x_val) usando la solución exacta si existe o interpolando la curva RK45."""
        if self.last_result is None:
            raise ValueError("Primero resuelva una ecuación diferencial.")

        res = self.last_result
        if res.particular_expr is not None and res.v_indep is not None:
            val = complex(res.particular_expr.subs(res.v_indep, x_val).evalf())
            if abs(val.imag) < 1e-6:
                return float(val.real), "Evaluado en solución analítica exacta"

        if res.numerical is not None:
            num = res.numerical
            t_min, t_max = float(min(num.t)), float(max(num.t))
            if t_min <= x_val <= t_max:
                # Ordenar por si x_final < x0
                order = num.t.argsort()
                y_interp = float(sp.Float(
                    __import__("numpy").interp(x_val, num.t[order], num.y_num[order])
                ))
                return y_interp, "Interpolado sobre curva numérica RK45"
            raise ValueError(f"El punto {x_val:g} está fuera del rango graficado [{t_min:g}, {t_max:g}].")

        raise ValueError("No hay curva disponible para evaluar en ese punto.")

    def _attach_numerical(
        self,
        result: ODEResult,
        x0: float,
        y0: float,
        xf: float,
        family_y0_raw: str = "",
    ) -> None:
        try:
            num = run_numerical_analysis(
                dydx_expr=result.dydx_expr,
                v_indep=result.v_indep,
                v_dep=result.v_dep,
                x0=x0,
                y0=y0,
                xf=xf,
                particular_expr=result.particular_expr,
                family_y0_raw=family_y0_raw,
            )
            result.numerical = num
            if num.warning:
                result.add_step("Numérico", "Advertencia visual", num.warning, "warning")
        except Exception as exc:
            result.numerical = None
            result.add_step("Numérico", "Aviso en simulación numérica", str(exc), "warning")

    def export_log(self, filepath: str) -> None:
        if self.last_result is None:
            raise ValueError("No hay procedimiento para guardar.")
        export_log_txt(filepath, self.last_result)

    def export_csv(self, filepath: str) -> None:
        if self.last_result is None or self.last_result.numerical is None:
            raise ValueError("No hay resultados numéricos para exportar.")
        export_numerical_csv(filepath, self.last_result)
