# -*- coding: utf-8 -*-
from typing import List, Optional
import numpy as np
import sympy as sp
from sympy import lambdify
from scipy.integrate import solve_ivp
from models.ode_models import CurveSeries, NumericalResult


def parse_family_y0(raw_text: str) -> List[float]:
    """Convierte una lista separada por comas (ej: '5, 20, 40, 75') en flotantes válidos."""
    if not raw_text or not raw_text.strip():
        return []
    values: List[float] = []
    for token in raw_text.replace(";", ",").split(","):
        tok = token.strip()
        if not tok:
            continue
        try:
            val = float(tok)
            if np.isfinite(val):
                values.append(val)
        except ValueError:
            raise ValueError(f"Valor inválido en familia de curvas: '{tok}'. Use números separados por comas.")
    return values


def _safe_eval_slope(f_num, t_val, y_val) -> float:
    with np.errstate(divide="ignore", invalid="ignore", over="ignore"):
        raw = f_num(t_val, y_val)
        c = complex(np.asarray(raw).flatten()[0])
        if abs(c.imag) > 1e-5 or not np.isfinite(c.real):
            return np.nan
        return float(c.real)


def run_numerical_analysis(
    dydx_expr: sp.Expr,
    v_indep: sp.Symbol,
    v_dep: sp.Symbol,
    x0: float,
    y0: float,
    xf: float,
    particular_expr: Optional[sp.Expr] = None,
    family_y0_raw: str = "",
    n_points: int = 50,
) -> NumericalResult:
    """Ejecuta RK45, evalúa la solución analítica con NumPy, calcula familia de curvas y campo de direcciones."""
    if not (np.isfinite(x0) and np.isfinite(y0) and np.isfinite(xf)):
        raise ValueError("x0, y0 y x_final deben ser números reales finitos.")
    if abs(xf - x0) < 1e-12:
        raise ValueError("x_final debe ser diferente de x0 para integrar numéricamente.")

    f_num = lambdify((v_indep, v_dep), dydx_expr, "numpy")

    # Validar pendiente inicial antes de lanzar el integrador
    initial_slope = _safe_eval_slope(f_num, x0, y0)
    if not np.isfinite(initial_slope):
        raise ValueError(
            f"La ecuación presenta una singularidad o división por cero en ({x0:g}, {y0:g}). Cambie x0 o y0."
        )

    def ode_system(t, y_arr):
        val = _safe_eval_slope(f_num, t, y_arr[0])
        return [val if np.isfinite(val) else 0.0]

    t_eval = np.linspace(x0, xf, n_points)
    sol = solve_ivp(ode_system, [x0, xf], [y0], t_eval=t_eval, method="RK45", rtol=1e-6, atol=1e-8)

    if not sol.success or len(sol.y) == 0 or len(sol.y[0]) < 2:
        raise ValueError(
            f"El integrador numérico no pudo completar el intervalo [{x0:g}, {xf:g}] (posible asíntota vertical)."
        )

    t_vals = sol.t
    y_num = sol.y[0]
    if not np.all(np.isfinite(y_num)):
        raise ValueError("La solución numérica divergió a infinito en el rango elegido. Reduzca x_final.")

    # Evaluar solución analítica particular con NumPy
    y_analytical = None
    abs_error = None
    max_error = None
    precision_pct = None
    if particular_expr is not None:
        try:
            f_exact = lambdify(v_indep, particular_expr, "numpy")
            with np.errstate(divide="ignore", invalid="ignore", over="ignore"):
                raw_exact = np.asarray(f_exact(t_vals), dtype=complex)
                if raw_exact.shape != t_vals.shape:
                    raw_exact = np.full_like(t_vals, complex(raw_exact.flatten()[0]), dtype=complex)
                if np.all(np.abs(np.imag(raw_exact)) < 1e-5):
                    exact_real = np.real(raw_exact)
                    if np.all(np.isfinite(exact_real)):
                        y_analytical = exact_real
                        abs_error = np.abs(y_analytical - y_num)
                        max_error = float(np.max(abs_error))
                        scale = max(float(np.max(np.abs(y_analytical))), 1.0)
                        rel_err = min(max_error / scale, 1.0)
                        precision_pct = max(0.0, (1.0 - rel_err) * 100.0)
        except Exception:
            y_analytical = None
            abs_error = None
            max_error = None
            precision_pct = None

    # Familia de curvas adicionales (si el usuario ingresó valores en 'Familia y0')
    family_curves: List[CurveSeries] = []
    extra_y0s = parse_family_y0(family_y0_raw)
    all_y_samples = [y_num]
    if y_analytical is not None:
        all_y_samples.append(y_analytical)

    for fy0 in extra_y0s:
        if abs(fy0 - y0) < 1e-9:
            continue
        if not np.isfinite(_safe_eval_slope(f_num, x0, fy0)):
            continue
        try:
            f_sol = solve_ivp(ode_system, [x0, xf], [fy0], t_eval=t_eval, method="RK45", rtol=1e-5, atol=1e-7)
            if f_sol.success and len(f_sol.y) > 0 and len(f_sol.y[0]) == len(t_eval):
                fy_vals = f_sol.y[0]
                if np.all(np.isfinite(fy_vals)):
                    family_curves.append(
                        CurveSeries(
                            y0=fy0,
                            t=f_sol.t,
                            y_num=fy_vals,
                            label=f"{v_dep.name}({x0:g}) = {fy0:g}",
                        )
                    )
                    all_y_samples.append(fy_vals)
        except Exception:
            continue

    # Límites adaptativos combinando curva principal y familia
    x_min, x_max = min(x0, xf), max(x0, xf)
    x_span = max(x_max - x_min, 1.0)
    x_pad = x_span * 0.14
    x_limits = (x_min - x_pad, x_max + x_pad)

    combined_y = np.concatenate(all_y_samples)
    y_valid = combined_y[np.isfinite(combined_y)]
    if len(y_valid) > 0:
        y_min, y_max = float(np.min(y_valid)), float(np.max(y_valid))
        if abs(y_max - y_min) < 1e-6:
            y_pad = max(abs(y_min) * 0.25, 2.0)
        else:
            y_pad = (y_max - y_min) * 0.14
        y_limits = (y_min - y_pad, y_max + y_pad)
    else:
        y_limits = (y0 - 5.0, y0 + 5.0)

    # Campo de direcciones adaptativo
    quiver_data = None
    warning = None
    try:
        x_grid = np.linspace(x_limits[0], x_limits[1], 22)
        y_grid = np.linspace(y_limits[0], y_limits[1], 18)
        X, Y = np.meshgrid(x_grid, y_grid)

        with np.errstate(divide="ignore", invalid="ignore", over="ignore"):
            slopes = f_num(X, Y)
            slopes = np.asarray(slopes, dtype=complex)
            slopes = np.real(slopes)
            if slopes.shape != X.shape:
                val = float(slopes.flatten()[0]) if slopes.size > 0 else 0.0
                slopes = np.full_like(X, val)

            aspect = (y_limits[1] - y_limits[0]) / max(x_limits[1] - x_limits[0], 1e-9)
            angles = np.arctan(slopes / max(aspect, 1e-9))
            U = np.cos(angles)
            V = np.sin(angles)
            mask = np.isfinite(U) & np.isfinite(V)
            quiver_data = (X[mask], Y[mask], U[mask], V[mask])
    except Exception as exc:
        warning = f"Advertencia en campo de direcciones: {exc}"

    return NumericalResult(
        t=t_vals,
        y_num=y_num,
        y_analytical=y_analytical,
        abs_error=abs_error,
        max_error=max_error,
        precision_pct=precision_pct,
        family_curves=family_curves,
        quiver_data=quiver_data,
        y_limits=y_limits,
        x_limits=x_limits,
        warning=warning,
    )
