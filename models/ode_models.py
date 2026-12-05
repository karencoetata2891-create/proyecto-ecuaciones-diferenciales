# -*- coding: utf-8 -*-
from dataclasses import dataclass, field
from typing import Any, List, Optional, Tuple
import numpy as np


@dataclass
class StepItem:
    badge: str
    title: str
    detail: str
    kind: str = "step"  # "step", "math", "success", "warning", "info"


@dataclass
class ODERequest:
    method: str
    expr1: str
    expr2: str
    var_indep: str = "x"
    var_dep: str = "y"
    x0: float = 0.0
    y0: float = 1.0
    xf: float = 5.0
    family_y0_raw: str = ""


@dataclass
class CurveSeries:
    y0: float
    t: np.ndarray
    y_num: np.ndarray
    label: str


@dataclass
class NumericalResult:
    t: np.ndarray
    y_num: np.ndarray
    y_analytical: Optional[np.ndarray] = None
    abs_error: Optional[np.ndarray] = None
    max_error: Optional[float] = None
    precision_pct: Optional[float] = None
    family_curves: List[CurveSeries] = field(default_factory=list)
    quiver_data: Optional[Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]] = None
    y_limits: Optional[Tuple[float, float]] = None
    x_limits: Optional[Tuple[float, float]] = None
    warning: Optional[str] = None


@dataclass
class ODEResult:
    success: bool
    method: str
    steps: List[StepItem] = field(default_factory=list)
    general_solution: Any = None
    particular_solution: Any = None
    particular_expr: Any = None
    dydx_expr: Any = None
    v_indep: Any = None
    v_dep: Any = None
    latex_solution: str = ""
    verification_status: str = "Pendiente"
    verification_ok: Optional[bool] = None
    summary_highlight: str = ""
    numerical: Optional[NumericalResult] = None
    error_message: Optional[str] = None

    def add_step(self, badge: str, title: str, detail: str, kind: str = "step") -> None:
        self.steps.append(StepItem(badge=badge, title=title, detail=detail, kind=kind))

    def to_plain_text(self) -> str:
        lines = [f"MÉTODO: {self.method}", "=" * 60]
        for s in self.steps:
            lines.append(f"[{s.badge}] {s.title}")
            if s.detail:
                lines.append(f"    {s.detail}")
        if self.summary_highlight:
            lines.append("-" * 60)
            lines.append(f"RESULTADO FINAL: {self.summary_highlight}")
        lines.append(f"VERIFICACIÓN SIMBÓLICA: {self.verification_status}")
        return "\n".join(lines)
