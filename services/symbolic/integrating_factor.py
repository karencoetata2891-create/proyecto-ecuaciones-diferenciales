# -*- coding: utf-8 -*-
import sympy as sp
from sympy import Eq, Function, simplify, exp, integrate
from models.ode_models import ODEResult
from .utils import safe_sympify, safe_latex


def solve_integrating_factor(P_str: str, v_indep: sp.Symbol, v_dep: sp.Symbol) -> ODEResult:
    """Cálculo del factor integrante μ(x) = exp(∫ P(x)dx)."""
    result = ODEResult(
        success=True,
        method="3. Factor integrante μ(x)",
        v_indep=v_indep,
        v_dep=v_dep,
    )

    P = safe_sympify(P_str, v_indep, v_dep)
    result.add_step("Paso 1", "Coeficiente lineal identificado", f"P({v_indep.name}) = {P}", "step")

    integral_P = integrate(P, v_indep)
    result.add_step("Paso 2", "Integración de P", f"∫ ({P}) d{v_indep.name} = {integral_P}", "math")

    mu = simplify(exp(integral_P))
    result.add_step("Paso 3", "Exponenciación", f"μ({v_indep.name}) = exp({integral_P}) = {mu}", "success")
    result.add_step(
        "Nota",
        "Paso intermedio",
        "El factor integrante transforma una EDO lineal en derivada exacta. Seleccione '2. Ecuación lineal' para resolverla completa y graficar.",
        "info",
    )

    mu_eq = Eq(Function("mu")(v_indep), mu)
    result.general_solution = mu_eq
    result.dydx_expr = None
    result.summary_highlight = f"μ({v_indep.name}) = {mu}"
    result.verification_ok = True
    result.verification_status = "Factor calculado (μ' = P·μ)"
    result.latex_solution = safe_latex(mu_eq)
    return result
