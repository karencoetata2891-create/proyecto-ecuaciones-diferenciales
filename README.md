# Solucionador de Ecuaciones Diferenciales Ordinarias (EDO) de Primer Orden

Aplicación de escritorio en Python con arquitectura modular por capas (MVC) para la resolución simbólica paso a paso, verificación analítica, validación numérica (Runge-Kutta 45) y visualización gráfica interactiva.

## Novedades de esta versión (v3)

- **Interfaz limpia tipo aplicación científica (sin apariencia de terminal):**
  - Selector rápido de **Tema Claro / Tema Oscuro** en la barra superior.
  - **Pestañas organizadas (`Procedimiento` y `Tabla Numérica`):** Pasos matemáticos redactados de forma limpia con tipografía moderna y una tabla real (`Treeview`) con filas alternadas.
  - **Tarjetas KPI de resumen:** Verificación simbólica de la EDO (`LHS - RHS = 0`), precisión numérica (%) y puntos de equilibrio / comportamiento del modelo.
- **Familia de curvas:** Permite graficar simultáneamente varias condiciones iniciales ($y_0$) sobre el mismo campo de direcciones.
- **Evaluador puntual interactivo:** Permite evaluar $y(x)$ en cualquier punto $x$ y marcarlo directamente sobre la gráfica.
- **Protección contra fallos:** Sanitización de entradas (multiplicación implícita como `2x` $\to$ `2*x`, potencias `^` $\to$ `**`), manejo de divisiones por cero, raíces complejas y singularidades en `solve_ivp`.

## Ejecución

```bash
pip install -r requirements.txt
python main.py
```

Para ejecutar las pruebas unitarias:
```bash
python -m unittest discover -s tests -v
```
