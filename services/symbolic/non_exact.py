# -*- coding: utf-8 -*-
import sympy as sp
from sympy import simplify, exp, integrate, diff
from models.ode_models import ODEResult
from .utils import safe_sympify
from .exact import solve_exact


def solve_non_exact(
    M_str: str,
    N_str: str,
    v_indep: sp.Symbol,
    v_dep: sp.Symbol,
    x0: float,
    y0: float,
) -> ODEResult:
    """Ecuaciones no exactas con búsqueda de factor integrante μ(x) o μ(y)."""
    result = ODEResult(
        success=True,
        method="5. Ecuación no exacta",
        v_indep=v_indep,
        v_dep=v_dep,
    )

    M = safe_sympify(M_str, v_indep, v_dep)
    N = safe_sympify(N_str, v_indep, v_dep)
    if N == 0:
        raise ValueError(f"N({v_indep.name},{v_dep.name}) no puede ser 0.")

    result.add_step(
        "Paso 1",
        "Ecuación diferencial dada",
        f"M = {M}   |   N = {N}",
        "step",
    )

    M_y = diff(M, v_dep)
    N_x = diff(N, v_indep)
    diferencia = simplify(M_y - N_x)
    result.add_step(
        "Paso 2",
        "Prueba de exactitud",
        f"∂M/∂{v_dep.name} - ∂N/∂{v_indep.name} = {diferencia}",
        "math",
    )

    if diferencia == 0:
        result.add_step("Info", "Ya es exacta", "Resolviendo directamente por el método de exactas.", "info")
        return solve_exact(str(M), str(N), v_indep, v_dep, x0, y0, result=result)

    # Caso A: Factor integrante μ(x)
    expr1 = sp.cancel(simplify((M_y - N_x) / N))
    result.add_step(
        "Paso 3A",
        f"Evaluando factor dependiente de {v_indep.name}",
        f"p({v_indep.name}) = (∂M/∂{v_dep.name} - ∂N/∂{v_indep.name}) / N = {expr1}",
        "math",
    )

    if not expr1.has(v_dep) and expr1 != 0:
        int_p = integrate(expr1, v_indep)
        mu = simplify(exp(int_p))
        result.add_step(
            "Paso 4",
            f"Factor integrante μ({v_indep.name}) encontrado",
            f"μ({v_indep.name}) = exp(∫ {expr1} d{v_indep.name}) = {mu}. Multiplicando la EDO por μ...",
            "success",
        )
        M_new = simplify(mu * M)
        N_new = simplify(mu * N)
        return solve_exact(str(M_new), str(N_new), v_indep, v_dep, x0, y0, result=result)

    # Caso B: Factor integrante μ(y)
    if M != 0:
        expr2 = sp.cancel(simplify((N_x - M_y) / M))
        result.add_step(
            "Paso 3B",
            f"Evaluando factor dependiente de {v_dep.name}",
            f"q({v_dep.name}) = (∂N/∂{v_indep.name} - ∂M/∂{v_dep.name}) / M = {expr2}",
            "math",
        )

        if not expr2.has(v_indep) and expr2 != 0:
            int_q = integrate(expr2, v_dep)
            mu = simplify(exp(int_q))
            result.add_step(
                "Paso 4",
                f"Factor integrante μ({v_dep.name}) encontrado",
                f"μ({v_dep.name}) = exp(∫ {expr2} d{v_dep.name}) = {mu}. Multiplicando la EDO por μ...",
                "success",
            )
            M_new = simplify(mu * M)
            N_new = simplify(mu * N)
            return solve_exact(str(M_new), str(N_new), v_indep, v_dep, x0, y0, result=result)

    result.add_step(
        "Aviso",
        "Sin factor integrante elemental de una variable",
        "No existe μ(x) ni μ(y) simple. Se procede con la aproximación numérica RK45.",
        "warning",
    )
    result.dydx_expr = simplify(-M / N)
    result.verification_ok = None
    result.verification_status = "Resuelta numéricamente (RK45)"
    return result
