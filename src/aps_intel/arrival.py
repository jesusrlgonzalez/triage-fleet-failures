"""¿Cuánto cambia la semana si el taller deja de atender por orden de llegada?

Las dos formas usan los mismos lugares por semana y las mismas alertas:

* Orden de llegada: entran las primeras alertas de la semana hasta llenar el taller. Si dos alertas tienen
  la misma fecha, va primero la que aparece antes en el archivo.
* Por riesgo y costo: entran las de mayor prioridad que superan el corte de costo. Puede dejar lugares libres.

La regla se elige solo con las semanas anteriores a las que se comparan. La lista por riesgo se arma
con todas las alertas de la semana; la de llegada, conforme entran. Lo que no cabe en una semana no pasa a la
siguiente: es una simplificación, igual para las dos formas.
"""
from __future__ import annotations

from dataclasses import replace

import numpy as np
import pandas as pd

from aps_intel.alert_calibrator import Settings, _week, fit_rule, outcome


def first_come(fecha: pd.Series, lugares: int) -> np.ndarray:
    """Marca las primeras ``lugares`` alertas de cada semana."""
    orden = pd.DataFrame({"semana": _week(fecha).to_numpy(), "fecha": fecha.to_numpy()}).sort_values("fecha", kind="stable")
    marca = np.zeros(len(fecha), bool)
    marca[orden.index[orden.groupby("semana").cumcount() < lugares]] = True
    return marca


def by_risk(prioridad: np.ndarray, fecha: pd.Series, corte: float, lugares: int) -> np.ndarray:
    """Marca, en cada semana, las ``lugares`` alertas de mayor prioridad que superan el corte."""
    t = pd.DataFrame({"semana": _week(fecha).to_numpy(), "p": prioridad})
    t = t[t["p"] >= corte].sort_values("p", ascending=False, kind="stable")
    marca = np.zeros(len(fecha), bool)
    marca[t.index[t.groupby("semana").cumcount() < lugares]] = True
    return marca


def compare(df: pd.DataFrame, st: Settings) -> dict:
    """Compara las dos formas en las últimas semanas, con el mismo cupo."""
    semana = _week(df["fecha"])
    semanas = np.sort(semana.unique())
    n = max(2, int(round(len(semanas) * st.fraccion_prueba)))
    if len(semanas) - n < 4:
        return dict(ok=False, motivo="Se necesitan al menos 6 semanas para comparar.")
    antes, prueba = df[semana < semanas[-n]], df[semana >= semanas[-n]].reset_index(drop=True)
    if antes["falla"].sum() < 3:
        return dict(ok=False, motivo="Hay muy pocas fallas en las primeras semanas para elegir la regla.")
    lugares = st.capacidad_semana or int(round(antes.groupby(_week(antes["fecha"]))["revisada"].sum().median()))
    if lugares < 1:
        return dict(ok=False, motivo="En las primeras semanas no hubo revisiones: escribe cuántas admite el taller.")

    regla = fit_rule(antes, replace(st, capacidad_semana=0))
    llegada = first_come(prueba["fecha"], lugares)
    riesgo = by_risk(regla.priority(prueba), prueba["fecha"], regla.corte, lugares)

    falla = prueba["falla"].to_numpy(bool)
    dif = st.costo_revision * (llegada.astype(float) - riesgo) + st.costo_falla * ((falla & ~llegada).astype(float) - (falla & ~riesgo))
    suma = pd.Series(dif).groupby(_week(prueba["fecha"]).to_numpy()).sum().to_numpy()
    rng = np.random.default_rng(st.semilla)
    boot = suma[rng.integers(0, len(suma), size=(st.remuestreos, len(suma)))].sum(axis=1)
    a = (1 - st.nivel) / 2
    lo, hi = (float(v) for v in np.quantile(boot, [a, 1 - a]))
    return dict(ok=True, semanas=n, lugares=lugares, cupo_supuesto=not st.capacidad_semana,
                llegada=outcome(prueba, llegada, st), riesgo=outcome(prueba, riesgo, st),
                ahorro=float(suma.sum()), ahorro_lo=lo, ahorro_hi=hi,
                veredicto="gana" if lo > 0 else ("pierde" if hi < 0 else "no se distingue"))
