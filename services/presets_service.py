# -*- coding: utf-8 -*-
from typing import Dict, List

METHODS = [
    "1. Variables separables",
    "2. Ecuación lineal",
    "3. Factor integrante μ(x)",
    "4. Ecuación exacta",
    "5. Ecuación no exacta",
    "6. Modelo Logístico (dP/dt)",
]

PRESETS: Dict[str, List[Dict[str, str]]] = {
    "1. Variables separables": [
        {
            "name": "Zill - Crecimiento exponencial: dy/dx = x * y",
            "indep": "x", "dep": "y", "expr1": "x", "expr2": "y",
            "x0": "0", "y0": "1", "xf": "2", "family": "0.5, 1.5, 2",
        },
        {
            "name": "Zill - Separable trigonométrica: dy/dx = cos(x) * y",
            "indep": "x", "dep": "y", "expr1": "cos(x)", "expr2": "y",
            "x0": "0", "y0": "2", "xf": "5", "family": "1, 3",
        },
        {
            "name": "Zill - Separable racional: dy/dx = -y**2 / (x + 1)",
            "indep": "x", "dep": "y", "expr1": "1/(x + 1)", "expr2": "-y**2",
            "x0": "0", "y0": "1", "xf": "5", "family": "0.5, 2",
        },
    ],
    "2. Ecuación lineal": [
        {
            "name": "Zill - Lineal estándar: dy/dx + 2*x*y = x",
            "indep": "x", "dep": "y", "expr1": "2*x", "expr2": "x",
            "x0": "0", "y0": "1", "xf": "3", "family": "0, 0.5, 1.5",
        },
        {
            "name": "Zill - Circuito eléctrico RL: di/dt + 2*i = 6",
            "indep": "t", "dep": "i", "expr1": "2", "expr2": "6",
            "x0": "0", "y0": "0", "xf": "4", "family": "1, 5",
        },
        {
            "name": "Zill - Coeficiente variable: dy/dx + (1/x)*y = 2",
            "indep": "x", "dep": "y", "expr1": "1/x", "expr2": "2",
            "x0": "1", "y0": "3", "xf": "5", "family": "1, 5",
        },
    ],
    "3. Factor integrante μ(x)": [
        {
            "name": "Ejemplo 1: P(x) = 3/x",
            "indep": "x", "dep": "y", "expr1": "3/x", "expr2": "",
            "x0": "1", "y0": "1", "xf": "5", "family": "",
        },
        {
            "name": "Ejemplo 2: P(x) = -2*x",
            "indep": "x", "dep": "y", "expr1": "-2*x", "expr2": "",
            "x0": "0", "y0": "1", "xf": "5", "family": "",
        },
    ],
    "4. Ecuación exacta": [
        {
            "name": "Zill - Exacta polinómica: (2*x*y)dx + (x**2 - 1)dy = 0",
            "indep": "x", "dep": "y", "expr1": "2*x*y", "expr2": "x**2 - 1",
            "x0": "2", "y0": "2", "xf": "5", "family": "1, 3",
        },
        {
            "name": "Zill - Exacta simétrica: (2*x + y)dx + (x + 2*y)dy = 0",
            "indep": "x", "dep": "y", "expr1": "2*x + y", "expr2": "x + 2*y",
            "x0": "0", "y0": "2", "xf": "4", "family": "1, 3",
        },
    ],
    "5. Ecuación no exacta": [
        {
            "name": "Zill - Caso A μ(x): (3*x*y + y**2)dx + (x**2 + x*y)dy = 0",
            "indep": "x", "dep": "y", "expr1": "3*x*y + y**2", "expr2": "x**2 + x*y",
            "x0": "1", "y0": "2", "xf": "5", "family": "1, 3",
        },
        {
            "name": "Zill - Caso B μ(y): (y)dx + (2*x - y*exp(y))dy = 0",
            "indep": "x", "dep": "y", "expr1": "y", "expr2": "2*x - y*exp(y)",
            "x0": "1", "y0": "1", "xf": "3", "family": "0.5, 2",
        },
    ],
    "6. Modelo Logístico (dP/dt)": [
        {
            "name": "Crecimiento hacia capacidad K=50 (P0=20, r=0.8)",
            "indep": "t", "dep": "P", "expr1": "0.8", "expr2": "50",
            "x0": "0", "y0": "20", "xf": "6", "family": "5, 35, 70",
        },
        {
            "name": "Población inicial pequeña (P0=1, r=1, K=10)",
            "indep": "t", "dep": "P", "expr1": "1", "expr2": "10",
            "x0": "0", "y0": "1", "xf": "8", "family": "3, 8, 14",
        },
    ],
}


def get_presets_for_method(method: str) -> List[Dict[str, str]]:
    return PRESETS.get(method, [])
