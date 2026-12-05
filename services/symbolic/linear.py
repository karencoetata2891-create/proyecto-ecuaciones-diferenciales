# -*- coding: utf-8 -*-
import sympy as sp
from sympy import Eq, Function, simplify, exp, integrate
from models.ode_models import ODEResult
from .utils import safe_sympify, verify_explicit_solution, safe_latex


def solve_linear(
    P_str: str,
    Q_str: str,
    v_indep: sp.Symbol,
    v_dep: sp.Symbol,
    x0: float,
    y0: float,
) -> ODEResult:
    """Resuelve ecuaciones lineales de primer orden mediante factor integrante."""
    result = ODEResult(
        success=True,
        method="2. Ecuación lineal",
        v_indep=v_indep,
        v_dep=v_dep,
    )

    P = safe_sympify(P_str, v_indep, v_dep)
    Q = safe_sympify(Q_str, v_indep, v_dep)
    y_func = Function(v_dep.name)(v_indep)

    result.add_step("Paso 1", "Forma estándar lineal", f"d{v_dep.name}/d{v_indep.name} + ({P})·{v_dep.name} = {Q}", "step")

    integral_P = integrate(P, v_indep)
    result.add_step("Paso 2", f"Integral del coeficiente P({v_indep.name})", f"∫ ({P}) d{v_indep.name} = {integral_P}", "math")

    mu = simplify(exp(integral_P))
    result.add_step("Paso 3", "Factor integrante", f"μ({v_indep.name}) = exp({integral_P}) = {mu}", "math")

    C = sp.Symbol("C")
    integral_mu_Q = integrate(mu * Q, v_indep)
    result.add_step("Paso 4", "Integral del producto μ·Q", f"∫ [({mu}) · ({Q})] d{v_indep.name} = {integral_mu_Q}", "math")

    sol_y = simplify((1 / mu) * (integral_mu_Q + C))
    general_eq = Eq(y_func, sol_y)
    dydx = simplify(Q - P * v_dep)

    result.general_solution = general_eq
    result.dydx_expr = dydx
    result.summary_highlight = f"{v_dep.name}({v_indep.name}) = {sol_y}"
    result.add_step("General", "Despeje de la solución general", f"{v_dep.name}({v_indep.name}) = {sol_y}", "success")

    candidate_to_verify = sol_y
    try:
        if not sol_y.has(sp.Integral):
            x0_sym = sp.nsimplify(x0, rational=True) if abs(x0 - round(x0, 4)) < 1e-9 else sp.Float(x0)
            y0_sym = sp.nsimplify(y0, rational=True) if abs(y0 - round(y0, 4)) < 1e-9 else sp.Float(y0)
            c_vals = sp.solve(Eq(sol_y.subs(v_indep, x0_sym), y0_sym), C)
            if c_vals:
                part_expr = simplify(sol_y.subs(C, c_vals[0]))
                part_eq = Eq(y_func, part_expr)
                result.particular_solution = part_eq
                result.particular_expr = part_expr
                result.summary_highlight = f"{v_dep.name}({v_indep.name}) = {part_expr}"
                result.add_step(
                    "Particular",
                    f"Evaluando {v_dep.name}({x0:g}) = {y0:g} (C = {simplify(c_vals[0])})",
                    f"{v_dep.name}({v_indep.name}) = {part_expr}",
                    "success",
                )
                result.latex_solution = safe_latex(part_eq)
                candidate_to_verify = part_expr
            else:
                result.latex_solution = safe_latex(general_eq)
        else:
            result.latex_solution = safe_latex(general_eq)
    except Exception:
        result.latex_solution = safe_latex(general_eq)

    ok, msg = verify_explicit_solution(candidate_to_verify, dydx, v_indep, v_dep)
    result.verification_ok = ok
    result.verification_status = msg
    if ok:
        result.add_step("Chequeo", "Comprobación automática en la EDO", msg, "info")

    return result
