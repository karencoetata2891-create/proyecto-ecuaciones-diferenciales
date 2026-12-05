# -*- coding: utf-8 -*-
import re
from typing import Any, Optional, Tuple
import sympy as sp
from sympy import Function, Eq, Derivative, dsolve, simplify
from sympy.parsing.sympy_parser import (
    parse_expr,
    standard_transformations,
    implicit_multiplication_application,
    convert_xor,
)

TRANSFORMATIONS = standard_transformations + (
    implicit_multiplication_application,
    convert_xor,
)


def safe_sympify(expr_str: str, v_indep: sp.Symbol, v_dep: Optional[sp.Symbol] = None) -> sp.Expr:
    """
    Convierte texto del usuario a expresión SymPy tolerando:
    - Potencias con '^' (ej: x^2 -> x**2)
    - Multiplicación implícita (ej: 2x -> 2*x, 3xy -> 3*x*y)
    - Nombres de variables que coinciden con letras reservadas de SymPy (N, S, I, E, Q, C)
    """
    if expr_str is None or not str(expr_str).strip():
        raise ValueError("La expresión matemática está vacía.")

    cleaned = str(expr_str).strip()
    # Separar variables pegadas como 'xy' cuando son los símbolos activos
    if v_dep is not None and len(v_indep.name) == 1 and len(v_dep.name) == 1:
        pair1 = f"{v_indep.name}{v_dep.name}"
        pair2 = f"{v_dep.name}{v_indep.name}"
        cleaned = re.sub(rf"\b{re.escape(pair1)}\b", f"{v_indep.name}*{v_dep.name}", cleaned)
        cleaned = re.sub(rf"\b{re.escape(pair2)}\b", f"{v_dep.name}*{v_indep.name}", cleaned)

    local_dict = {
        v_indep.name: v_indep,
        "e": sp.E,
        "pi": sp.pi,
        "sen": sp.sin,
        "tg": sp.tan,
        "ln": sp.log,
    }
    if v_dep is not None:
        local_dict[v_dep.name] = v_dep

    try:
        expr = parse_expr(cleaned, local_dict=local_dict, transformations=TRANSFORMATIONS, evaluate=True)
    except Exception as exc:
        raise ValueError(f"No se pudo interpretar '{expr_str}'. Revise paréntesis y operadores. ({exc})")

    if not isinstance(expr, sp.Basic):
        raise ValueError(f"La entrada '{expr_str}' no es una expresión matemática válida.")

    return expr


def compute_particular_solution(
    dydx_expr: sp.Expr,
    v_indep: sp.Symbol,
    v_dep: sp.Symbol,
    x0: float,
    y0: float,
) -> Tuple[Optional[sp.Eq], Optional[sp.Expr]]:
    """Intenta obtener la solución particular explícita y(x) usando la condición inicial y(x0)=y0."""
    try:
        y_func = Function(v_dep.name)(v_indep)
        ode_eq = Eq(Derivative(y_func, v_indep), dydx_expr.subs(v_dep, y_func))
        x0_sym = sp.nsimplify(x0, rational=True) if abs(x0 - round(x0, 4)) < 1e-9 else sp.Float(x0)
        y0_sym = sp.nsimplify(y0, rational=True) if abs(y0 - round(y0, 4)) < 1e-9 else sp.Float(y0)
        part_sol = dsolve(ode_eq, y_func, ics={y_func.subs(v_indep, x0_sym): y0_sym})

        if isinstance(part_sol, list):
            for candidate in part_sol:
                if isinstance(candidate, sp.Equality) and candidate.lhs == y_func:
                    try:
                        val = complex(candidate.rhs.subs(v_indep, x0).evalf())
                        if abs(val.imag) < 1e-6 and abs(val.real - y0) < 1e-3:
                            return candidate, simplify(candidate.rhs)
                    except Exception:
                        continue
            return None, None

        if isinstance(part_sol, sp.Equality) and part_sol.lhs == y_func:
            rhs = simplify(part_sol.rhs)
            if not rhs.has(sp.Integral):
                return part_sol, rhs
    except Exception:
        pass
    return None, None


def verify_explicit_solution(
    y_expr: sp.Expr,
    dydx_expr: sp.Expr,
    v_indep: sp.Symbol,
    v_dep: sp.Symbol,
) -> Tuple[bool, str]:
    """Verifica simbólicamente si y(x) satisface dy/dx = f(x, y(x))."""
    try:
        if y_expr is None or dydx_expr is None:
            return False, "No verificable"
        lhs = sp.diff(y_expr, v_indep)
        rhs = dydx_expr.subs(v_dep, y_expr)
        diff_check = simplify(lhs - rhs)
        if diff_check == 0:
            return True, "Verificada (dy/dx - f(x,y) = 0)"
        # Segundo intento con expand / trigsimp
        if simplify(sp.expand(lhs - rhs)) == 0 or sp.trigsimp(lhs - rhs) == 0:
            return True, "Verificada (dy/dx - f(x,y) = 0)"
        return False, f"Residuo simbólico: {diff_check}"
    except Exception:
        return False, "Verificación omitida"


def verify_implicit_solution(
    F_expr: sp.Expr,
    M_expr: sp.Expr,
    N_expr: sp.Expr,
    v_indep: sp.Symbol,
    v_dep: sp.Symbol,
) -> Tuple[bool, str]:
    """Verifica que dF/dx = M y dF/dy = N en ecuaciones exactas o reducidas a exactas."""
    try:
        check_x = simplify(sp.diff(F_expr, v_indep) - M_expr)
        check_y = simplify(sp.diff(F_expr, v_dep) - N_expr)
        if check_x == 0 and check_y == 0:
            return True, "Verificada (∂F/∂x = M y ∂F/∂y = N)"
        return False, "Verificación parcial"
    except Exception:
        return False, "Verificación omitida"


def safe_latex(expr: Any) -> str:
    """Genera representación LaTeX segura para renderizado en Matplotlib."""
    if expr is None:
        return ""
    try:
        if isinstance(expr, list) and len(expr) > 0:
            expr = expr[0]
        return sp.latex(expr)
    except Exception:
        return str(expr)
