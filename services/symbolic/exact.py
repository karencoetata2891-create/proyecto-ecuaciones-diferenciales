# -*- coding: utf-8 -*-
import sympy as sp
from sympy import Eq, simplify, integrate, diff
from models.ode_models import ODEResult
from .utils import safe_sympify, verify_implicit_solution, safe_latex


def solve_exact(
    M_str: str,
    N_str: str,
    v_indep: sp.Symbol,
    v_dep: sp.Symbol,
    x0: float,
    y0: float,
    result: ODEResult = None,
) -> ODEResult:
    """Ecuaciones exactas: M(x,y)dx + N(x,y)dy = 0."""
    if result is None:
        result = ODEResult(
            success=True,
            method="4. Ecuación exacta",
            v_indep=v_indep,
            v_dep=v_dep,
        )

    M = safe_sympify(M_str, v_indep, v_dep)
    N = safe_sympify(N_str, v_indep, v_dep)
    if N == 0:
        raise ValueError(f"N({v_indep.name},{v_dep.name}) no puede ser 0.")

    result.add_step(
        "Paso 1",
        "Funciones diferenciales M y N",
        f"M({v_indep.name},{v_dep.name}) = {M}   |   N({v_indep.name},{v_dep.name}) = {N}",
        "step",
    )

    M_y = diff(M, v_dep)
    N_x = diff(N, v_indep)
    result.add_step(
        "Paso 2",
        "Derivadas parciales cruzadas",
        f"∂M/∂{v_dep.name} = {M_y}   |   ∂N/∂{v_indep.name} = {N_x}",
        "math",
    )

    diferencia = simplify(M_y - N_x)
    if diferencia != 0:
        result.add_step(
            "Alerta",
            "La ecuación NO es exacta",
            f"∂M/∂{v_dep.name} - ∂N/∂{v_indep.name} = {diferencia} ≠ 0. Cambie al método '5. Ecuación no exacta'.",
            "warning",
        )
        result.dydx_expr = None
        result.verification_ok = False
        result.verification_status = "No exacta (∂M/∂y ≠ ∂N/∂x)"
        return result

    result.add_step("Paso 3", "Criterio de exactitud cumplido", f"∂M/∂{v_dep.name} = ∂N/∂{v_indep.name} (Diferencia = 0)", "success")

    int_M = integrate(M, v_indep)
    result.add_step("Paso 4", f"Integración parcial respecto a {v_indep.name}", f"F({v_indep.name},{v_dep.name}) = {int_M} + g({v_dep.name})", "step")

    deriv_int_M = diff(int_M, v_dep)
    phi_prime = simplify(N - deriv_int_M)
    result.add_step("Paso 5", f"Determinación de g'({v_dep.name})", f"g'({v_dep.name}) = N - ∂/∂{v_dep.name}[∫M d{v_indep.name}] = {phi_prime}", "math")

    phi = integrate(phi_prime, v_dep)
    result.add_step("Paso 6", f"Integración de g'({v_dep.name})", f"g({v_dep.name}) = {phi}", "math")

    F = simplify(int_M + phi)
    C = sp.Symbol("C")
    sol_implicit = Eq(F, C)

    result.general_solution = sol_implicit
    result.dydx_expr = simplify(-M / N)
    result.summary_highlight = str(sol_implicit)
    result.latex_solution = safe_latex(sol_implicit)
    result.add_step("General", "Solución implícita F(x,y) = C", str(sol_implicit), "success")

    # Evaluar C con condición inicial
    try:
        x0_sym = sp.nsimplify(x0, rational=True) if abs(x0 - round(x0, 4)) < 1e-9 else sp.Float(x0)
        y0_sym = sp.nsimplify(y0, rational=True) if abs(y0 - round(y0, 4)) < 1e-9 else sp.Float(y0)
        c_val = simplify(F.subs({v_indep: x0_sym, v_dep: y0_sym}))
        if c_val.is_finite:
            part_imp = Eq(F, c_val)
            result.particular_solution = part_imp
            result.summary_highlight = str(part_imp)
            result.latex_solution = safe_latex(part_imp)
            result.add_step("Particular", f"Evaluando condición ({x0:g}, {y0:g})", str(part_imp), "success")

            y_sols = sp.solve(part_imp, v_dep)
            for cand in y_sols:
                try:
                    val = complex(cand.subs(v_indep, x0).evalf())
                    if abs(val.imag) < 1e-6 and abs(val.real - y0) < 1e-3:
                        result.particular_expr = simplify(cand)
                        break
                except Exception:
                    continue
    except Exception:
        pass

    ok, msg = verify_implicit_solution(F, M, N, v_indep, v_dep)
    result.verification_ok = ok
    result.verification_status = msg
    if ok:
        result.add_step("Chequeo", "Comprobación del potencial F", msg, "info")

    return result
