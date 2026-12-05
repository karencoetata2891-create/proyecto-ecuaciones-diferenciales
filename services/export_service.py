# -*- coding: utf-8 -*-
import csv
from models.ode_models import ODEResult


def export_log_txt(filepath: str, result: ODEResult) -> None:
    """Exporta el procedimiento completo a un archivo .txt limpio."""
    with open(filepath, "w", encoding="utf-8") as f:
        f.write("REPORTE DE RESOLUCIÓN - SOLUCIONADOR DE EDOS\n")
        f.write("=" * 60 + "\n\n")
        f.write(result.to_plain_text())
        f.write("\n")


def export_numerical_csv(filepath: str, result: ODEResult) -> None:
    """Exporta la tabla numérica (RK45 y solución exacta si existe) a CSV."""
    if result is None or result.numerical is None:
        raise ValueError("No hay resultados numéricos disponibles para exportar.")

    num = result.numerical
    indep_name = result.v_indep.name if result.v_indep is not None else "x"
    dep_name = result.v_dep.name if result.v_dep is not None else "y"
    has_exact = num.y_analytical is not None and num.abs_error is not None

    with open(filepath, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        if has_exact:
            writer.writerow(["Paso", indep_name, f"{dep_name}_Exacta", f"{dep_name}_RK45", "Diferencia_Abs"])
            for i in range(len(num.t)):
                writer.writerow([
                    i,
                    f"{num.t[i]:.6f}",
                    f"{num.y_analytical[i]:.6f}",
                    f"{num.y_num[i]:.6f}",
                    f"{num.abs_error[i]:.6e}",
                ])
        else:
            writer.writerow(["Paso", indep_name, f"{dep_name}_RK45"])
            for i in range(len(num.t)):
                writer.writerow([i, f"{num.t[i]:.6f}", f"{num.y_num[i]:.6f}"])
