# -*- coding: utf-8 -*-
import sympy as sp
from sympy import Function, Eq, Derivative, dsolve, simplify, exp
from models.ode_models import ODEResult
from .utils import safe_sympify, verify_explicit_solution, safe_latex


def solve_logistic(
    r_str: str,
    K_str: str,
    v_indep: sp.Symbol,
    v_dep: sp.Symbol,
    x0: float,
    y0: float,
) -> ODEResult:
    """Modelo matemático de Crecimiento Logístico: dP/dt = r*P*(1 - P/K)."""
    result = ODEResult(
        success=True,
        method="6. Modelo Logístico (dP/dt)",
        v_indep=v_indep,
        v_dep=v_dep,
    )

    r = safe_sympify(r_str, v_indep, v_dep)
    K = safe_sympify(K_str, v_indep, v_dep)
    if K == 0:
        raise ValueError("La capacidad de carga K no puede ser 0.")

    dydx_expr = r * v_dep * (1 - v_dep / K)

    result.add_step(
        "Paso 1",
        "Planteamiento del modelo logístico",
        f"d{v_dep.name}/d{v_indep.name} = {r} · {v_dep.name} · (1 - {v_dep.name}/{K})",
        "step",
    )

    # Análisis cualitativo
    qual_lines = [
        f"• Tasa intrínseca: r = {r}   |   Capacidad de carga: K = {K}",
        f"• Equilibrios: {v_dep.name} = 0 (inestable) y {v_dep.name} = {K} (estable)",
    ]
    try:
        k_val = float(K.evalf())
        r_val = float(r.evalf())
        qual_lines.append(f"• Punto de inflexión (máx. crecimiento): {v_dep.name} = {k_val / 2:g}")
        if abs(y0) < 1e-12 or abs(y0 - k_val) < 1e-9:
            trend = "en equilibrio constante."
        elif 0 < y0 < k_val and r_val > 0:
            trend = f"crecimiento sigmoidal hacia K = {k_val:g}."
        elif y0 > k_val and r_val > 0:
            trend = f"decrecimiento asintótico hacia K = {k_val:g}."
        else:
            trend = "evolución según signo de r."
        qual_lines.append(f"• Dinámica con {v_dep.name}({x0:g}) = {y0:g}: {trend}")
    except Exception:
        pass

    result.add_step("Paso 2", "Análisis cualitativo de equilibrios", "\n".join(qual_lines), "math")

    y_func = Function(v_dep.name)(v_indep)
    eq = Eq(Derivative(y_func, v_indep), dydx_expr.subs(v_dep, y_func))

    try:
        sol = dsolve(eq, y_func)
        result.general_solution = sol
        result.add_step("Paso 3", "Solución general simbólica", str(sol), "step")
    except Exception:
        result.add_step("Paso 3", "Solución simbólica compleja", "Se utilizará la forma cerrada particular.", "info")

    # Solución particular cerrada
    try:
        if abs(y0) > 1e-12:
            x0_sym = sp.nsimplify(x0, rational=True) if abs(x0 - round(x0, 4)) < 1e-9 else sp.Float(x0)
            y0_sym = sp.nsimplify(y0, rational=True) if abs(y0 - round(y0, 4)) < 1e-9 else sp.Float(y0)
            part_expr = simplify(K / (1 + ((K - y0_sym) / y0_sym) * exp(-r * (v_indep - x0_sym))))
            part_eq = Eq(y_func, part_expr)
            result.particular_solution = part_eq
            result.particular_expr = part_expr
            result.summary_highlight = str(part_eq)
            result.latex_solution = safe_latex(part_eq)
            result.add_step("Particular", f"Solución cerrada con {v_dep.name}({x0:g}) = {y0:g}", str(part_eq), "success")
        else:
            part_expr = sp.Integer(0)
            part_eq = Eq(y_func, 0)
            result.particular_solution = part_eq
            result.particular_expr = part_expr
            result.summary_highlight = str(part_eq)
            result.latex_solution = safe_latex(part_eq)
            result.add_step("Particular", "Solución trivial en equilibrio", str(part_eq), "success")

        ok, msg = verify_explicit_solution(result.particular_expr, dydx_expr, v_indep, v_dep)
        result.verification_ok = ok
        result.verification_status = msg
        if ok:
            result.add_step("Chequeo", "Comprobación automática en la EDO", msg, "info")
    except Exception:
        if result.general_solution is not None:
            result.latex_solution = safe_latex(result.general_solution)

    result.dydx_expr = dydx_expr
    return result
