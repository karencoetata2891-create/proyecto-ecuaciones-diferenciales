# -*- coding: utf-8 -*-
import sympy as sp
from sympy import Function, Eq, Derivative, dsolve, simplify, integrate
from models.ode_models import ODEResult
from .utils import safe_sympify, compute_particular_solution, verify_explicit_solution, safe_latex


def solve_separable(
    g_str: str,
    h_str: str,
    v_indep: sp.Symbol,
    v_dep: sp.Symbol,
    x0: float,
    y0: float,
) -> ODEResult:
    """Resuelve ecuaciones diferenciales por variables separables: dy/dx = g(x)*h(y)."""
    result = ODEResult(
        success=True,
        method="1. Variables separables",
        v_indep=v_indep,
        v_dep=v_dep,
    )

    g = safe_sympify(g_str, v_indep, v_dep)
    h = safe_sympify(h_str, v_indep, v_dep)
    if h == 0:
        raise ValueError(f"h({v_dep.name}) no puede ser 0 porque se divide entre h({v_dep.name}).")

    y_func = Function(v_dep.name)(v_indep)
    dydx = simplify(g * h)

    result.add_step("Paso 1", "Forma separable identificada", f"d{v_dep.name}/d{v_indep.name} = ({g}) · ({h})", "step")
    result.add_step("Paso 2", "Separación de variables", f"[1 / ({h})] d{v_dep.name} = ({g}) d{v_indep.name}", "step")

    int_left = integrate(1 / h, v_dep)
    int_right = integrate(g, v_indep)
    result.add_step("Paso 3", f"Integración respecto a {v_dep.name}", f"∫ [1 / ({h})] d{v_dep.name} = {int_left}", "math")
    result.add_step("Paso 4", f"Integración respecto a {v_indep.name}", f"∫ ({g}) d{v_indep.name} = {int_right} + C", "math")
    result.add_step("Paso 5", "Igualación de primitivas", f"{int_left} = {int_right} + C", "step")

    eq = Eq(Derivative(y_func, v_indep), g * h.subs(v_dep, y_func))
    sol = dsolve(eq, y_func)

    result.general_solution = sol
    result.dydx_expr = dydx
    result.summary_highlight = str(sol)
    result.add_step("General", "Solución general obtenida", str(sol), "success")

    # Verificar solución general explícita si SymPy la despejó
    candidate_to_verify = None
    if isinstance(sol, sp.Equality) and sol.lhs == y_func:
        candidate_to_verify = sol.rhs
    elif isinstance(sol, list) and len(sol) > 0 and isinstance(sol[0], sp.Equality):
        candidate_to_verify = sol[0].rhs

    part_sol, part_expr = compute_particular_solution(dydx, v_indep, v_dep, x0, y0)
    if part_sol is not None:
        result.particular_solution = part_sol
        result.particular_expr = part_expr
        result.summary_highlight = str(part_sol)
        result.add_step(
            "Particular",
            f"Solución particular con {v_dep.name}({x0:g}) = {y0:g}",
            str(part_sol),
            "success",
        )
        result.latex_solution = safe_latex(part_sol)
        candidate_to_verify = part_expr
    else:
        result.latex_solution = safe_latex(sol)

    ok, msg = verify_explicit_solution(candidate_to_verify, dydx, v_indep, v_dep)
    result.verification_ok = ok
    result.verification_status = msg
    if ok:
        result.add_step("Chequeo", "Comprobación automática en la EDO", msg, "info")

    return result
