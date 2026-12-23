"""Orden de llegada frente a riesgo, con el mismo cupo de taller."""
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from aps_intel import alert_calibrator as ac
from aps_intel import alert_intake as ai
from aps_intel import arrival as ar


@pytest.fixture(scope="module")
def df():
    return ai.validate(ai.example_data())[0]


def _por_semana(marca, fecha):
    return pd.Series(marca).groupby(fecha.dt.to_period("W-SUN").to_numpy()).sum()


def test_both_ways_respect_the_weekly_slots(df):
    llegada = ar.first_come(df["fecha"], 7)
    riesgo = ar.by_risk(df["puntaje"].to_numpy(), df["fecha"], 0.0, 7)
    assert _por_semana(llegada, df["fecha"]).max() == 7 and _por_semana(riesgo, df["fecha"]).max() == 7


def test_first_come_takes_the_earliest_alerts_even_if_the_file_is_unsorted():
    fecha = pd.Series(pd.to_datetime(["2026-03-05", "2026-03-02", "2026-03-03", "2026-03-02", "2026-03-10"]))
    assert ar.first_come(fecha, 2).tolist() == [False, True, False, True, True]


def test_by_risk_takes_the_highest_above_the_cut():
    fecha = pd.Series(pd.to_datetime(["2026-03-02"] * 4))
    assert ar.by_risk(np.array([0.1, 0.9, 0.5, 0.7]), fecha, 0.6, 3).tolist() == [False, True, False, True]


def test_saving_is_the_cost_difference_and_the_capacity_is_used(df):
    r = ar.compare(df, ac.Settings(capacidad_semana=15))
    assert r["ok"] and r["lugares"] == 15 and not r["cupo_supuesto"]
    assert r["ahorro"] == pytest.approx(r["llegada"]["costo"] - r["riesgo"]["costo"])
    assert r["llegada"]["revisiones"] <= 15 * r["semanas"] and r["riesgo"]["revisiones"] <= 15 * r["semanas"]


def test_readme_figures_are_the_ones_the_demo_button_shows():
    demo = ai.validate(ai.example_with_errors())[0]
    r = ar.compare(demo, ac.Settings())
    ll, ri = r["llegada"], r["riesgo"]
    assert (r["semanas"], r["lugares"]) == (9, 30)
    readme = (Path(__file__).resolve().parents[1] / "README.es.md").read_text(encoding="utf-8")
    assert f"| Por orden de llegada | {ll['revisiones']} | {ll['fallas_en_ruta']} |" in readme
    assert f"| Primero lo más riesgoso | {ri['revisiones']} | {ri['fallas_en_ruta']} |" in readme
    assert r["veredicto"] == "gana" and r["cupo_supuesto"]


def test_random_scores_do_not_win(df):
    ruido = df.assign(puntaje=np.random.default_rng(3).uniform(0, 100, len(df)))
    assert ar.compare(ruido, ac.Settings(capacidad_semana=15))["veredicto"] != "gana"


def test_short_history_says_why(df):
    corto = df[df["fecha"] < df["fecha"].min() + pd.Timedelta(days=28)]
    r = ar.compare(corto, ac.Settings())
    assert not r["ok"] and r["motivo"]
