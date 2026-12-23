# Triage: which trucks do I check first?

*English · [Español](README.es.md) · [Deutsch](README.de.md)*

**[Try it](https://huggingface.co/spaces/JesusRLGonzalez/aps-failure-intelligence)** | **[Project page](https://jesusrlgonzalez.github.io/triage-fleet-failures/)**

**The question.** A workshop cannot check every truck. Which ones go in first?

**The answer: about 45 in every 1,000.** On real Scania data, that list found 359 of the 375 air-system failures and missed 16. It is a test on public data from 2016, not a fleet in operation.

## How I thought about it

1. **What it looked like.** With 375 air-system failures in 16,000 trucks, a model that always says "it is not the air system" is right 98 times out of 100. And it is useless.
2. **What stopped me.** Mistakes do not cost the same. Scania published its costs: missing a failure is worth 500, an unnecessary check 10. So the cut-off comes from cost, not from accuracy.
3. **What I compared it with.** Checking none (187,500) and checking all (156,250). The list costs 11,540, in Scania's units, which are not money.
4. **What I discarded.** Saying I won. The top three of the original challenge scored 9,920, 10,900 and 11,480: I am in the same range, not above.
5. **What I would do.** Eight weeks in parallel: the list is produced, but the workshop manager decides as today. Then compare.

I trained for four years at a German metalworking plant that built containers for storing hydrogen and hydrocarbons. With parts like those, letting a defect through does not cost the same as checking once too often. That is where my way of ordering this problem comes from: not by arrival, but by what a mistake costs.

In a workshop, data is not what is scarce: slots are. That is why the result is not a score, but a list that fits in the week.

## Against first come, first served

The demo compares two ways of filling the same slots. On a **simulated** fleet, with 30 slots a week over 9 weeks:

| How the workshop is filled | Checks | Failures on the road |
|---|---:|---:|
| First come, first served | 270 | 39 |
| Riskiest first | 260 | 11 |

If your workshop already filters by alert type, the advantage is smaller: 9 failures on the road against 23, with somewhat more checks (306 against 275).

## What your company would need

| You need | Detail |
|---|---|
| Alerts | Unit, date, alert type, whether it was checked and whether there was a failure. At least 8 weeks |
| Costs | One check and one failure on the road |
| A person | Whoever decides which unit goes to the workshop |

**Does this happen where you work?** [Write to me](https://jesusrlgonzalez.github.io/landing/productos/).

> **Provenance.** Version 2 of a personal project started in October 2026. The history keeps the original dates; the author's details were unified.

---

# Technical detail

[![CI](https://github.com/jesusrlgonzalez/triage-fleet-failures/actions/workflows/ci.yml/badge.svg)](https://github.com/jesusrlgonzalez/triage-fleet-failures/actions/workflows/ci.yml)
![Python 3.13](https://img.shields.io/badge/python-3.13-blue) ![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-green)

**Question.** Which trucks should go to the workshop for an Air Pressure System (APS) check, when a missed APS failure costs 500 and an unnecessary check costs 10? These are the official costs published by Scania with the data.

**Scope.** Scania's public APS dataset (UCI, 2016): the result is a benchmark on public data, not a trial on an operating fleet, and costs are abstract challenge units, not money. The weekly fleet retrospective in the demo uses a **simulated** fleet. No model runs at a customer.

**Answer, on Scania's official test set (16,000 trucks, evaluated once):**

| | Result |
|---|---|
| **Official cost** | **11,540** (95 % interval 7,940 – 15,661) vs **187,500** with no triage: **−94 %**, in IDA 2016 challenge cost units (not currency; not a saving measured at a company) |
| Failures caught | 359 of 375 (**95.7 %** recall) |
| Workshop load | **44.6 checks per 1,000 trucks**; one in two checks finds a real failure |
| Published reference | IDA 2016 challenge top three: 9,920 / 10,900 / 11,480. Same range; the interval cannot separate them |
| Robustness | Saves 88–96 % against no triage for any miss-to-check cost ratio from 10 : 1 to 100 : 1; 90.7–94.7 % when only the check cost moves from ×0.8 to ×3 ([below](#sensitivity-to-the-cost-of-a-check)) |

![Cost vs threshold](reports/figures/cost_vs_threshold.png)

## Sensitivity to the cost of a check

What if an unnecessary workshop check costs more than 10? Only that cost changes; a missed failure stays at 500. Each threshold is chosen on training out-of-fold scores, and the official test set only reports the consequences (`python -B -m aps_intel.sensitivity`, [report](reports/sensitivity/sensitivity.json)). Units are IDA 2016 challenge cost units, not money.

| Check cost | Threshold (chosen on training) | Checks / 1,000 | Unnecessary checks | Missed failures | Cost | vs no triage | Re-chosen − fixed threshold, 95 % |
|---|---:|---:|---:|---:|---:|---:|---|
| 8 (×0.8) | 0.00115 | 46.0 | 375 | 14 | 10,000 | −94.7 % | −2,372 to +200 |
| **10 (official)** | **0.00136** | **44.6** | **354** | **16** | **11,540** | **−93.8 %** | same rule |
| 12 (×1.2) | 0.00136 | 44.6 | 354 | 16 | 12,248 | −93.5 % | same rule |
| 15 (×1.5) | 0.00136 | 44.6 | 354 | 16 | 13,310 | −92.9 % | same rule |
| 20 (×2) | 0.00298 | 38.6 | 261 | 19 | 14,720 | −92.1 % | −1,900 to +1,580 |
| 30 (×3) | 0.00429 | 35.4 | 213 | 22 | 17,390 | −90.7 % | −3,470 to +1,420 |

- **The rule is stable.** From 10 to 15 the chosen threshold does not change; from 20 it rises and the workshop load falls, as expected.
- **Re-choosing the threshold is not demonstrably better** than keeping the official one: every 95 % interval of the difference includes zero.
- **When it stops paying.** The official threshold only costs as much as checking no truck if a check costs about 35 times more (348 per check, on training data).
- **Workshop capacity** (illustrative): with room for 30 checks per 1,000 trucks the cost rises to 13,130 (22 missed failures); with 20, to 23,300 (45 missed).

## Use it with your fleet's alerts

Scania's 170 readings are internal to the manufacturer, so the product is the **method**: choose which alerts deserve a workshop check from their cost, and watch the workload every week. In the [live demo](https://huggingface.co/spaces/JesusRLGonzalez/aps-failure-intelligence), mode **«Tus alertas»** (Spanish):

1. Download the template or upload your telematics export (`.xlsx` or `.csv`): unit, date, alert type, optional risk score, whether it was checked and whether a failure was confirmed (found in the shop or a breakdown on the road within 30 days).
2. Enter the cost of a check, the extra cost of a road breakdown and, optionally, the weekly workshop capacity.
3. Get the cost-optimal rule, the expected weekly band of checks, a time-split retrospective against what was actually done (90 % bootstrap interval by week) and a one-page report.
4. Every Monday, upload the new week: you get the list of units to send to the shop and an alert if the load or the alert mix moves (chi-square decision, PSI size).

On the simulated example fleet (140 tractors, 26 weeks), the rule chosen on the first 17 weeks would have cost **MXN 476 k less** than the current practice over the last 9 weeks (90 % interval 206–724 k), with 9 road breakdowns instead of 23. The file is processed in the visitor's browser and never leaves it. Pilot protocol and stop criteria: [`docs/MVP_PILOTO.md`](docs/MVP_PILOTO.md) (Spanish).

**Demonstration case P01 (level A, fictitious company, synthetic data, no real pilot):** weekly triage under a hard workshop cap, starting from an export with seven kinds of data defects, with human review, suspension rules, three scenarios and a cost, capacity and score-quality sensitivity. Verdict: approved with reservations (self-assessment). [`docs/pilots/P01/`](docs/pilots/P01/README.md) (Spanish).

## Why this result can be trusted

- **One look at the test set.** It is sealed in code (`load_holdout` raises `HoldoutSealed` unless called for the final evaluation) and a reservation file blocks a second evaluation. The rules for that evaluation and the analysis plan were committed **before** it ran.
- **Leakage-safe threshold.** In cross-validation every fold is scored with a threshold chosen on the other folds only. The final threshold comes from training out-of-fold scores.
- **Pre-registered choices.** Candidates (phase 4) and a fixed 12-configuration tuning budget (phase 5) were committed before their results existed. Tuning gained 0.5 %, inside the model's seed noise, and is reported as such.
- **Byte-verified data.** The official files are kept as gzip copies whose decompressed SHA256 equals the published files; tests reject any edited byte.
- **Claims stay in scope.** This classifies current readings under a cost matrix. It does not forecast when a failure will happen, it does not claim causes, and the costs are the challenge's abstract units, not money.

## Method, phase by phase

| Phase | Output |
|---|---|
| 1 · Intake and audit | [01](docs/01_data_intake_and_audit.md): 60,000 trucks, 1.7 % failures, missingness is informative |
| 2 · Problem contract | [02](docs/02_problem_contract.md): official cost as the only selection metric |
| 3 · Baseline and protocol | [03](docs/03_baseline.md): logistic regression 52,100 vs 500,000 trivial (training CV; 49,550–52,950 on other processors, [why](docs/03_baseline.md#reproducibility-across-processors)) |
| 4 · Candidates | [04](docs/04_candidates.md): LightGBM + missing indicators, 34,600 |
| 5 · Controlled tuning | [05](docs/05_tuning.md): 34,440; seed spread 33,220 – 38,480 |
| 6 · Single final evaluation | [06](docs/06_final_evaluation.md): 11,540 on the official test set |
| 7 · Errors, uncertainty, economics | [07](docs/07_errors_uncertainty_economics.md): bootstrap, cost-ratio sensitivity, calibration, drivers |
| 8 · Model Card and release | [MODEL_CARD.md](MODEL_CARD.md) |
| 9 · Stress test and monitoring | [09](docs/09_stress_test_and_monitoring.md): 8 injected defects; 5 alerts, 1 warning, 2 invisible by design |
| 10 · Recalibration | [10](docs/10_calibration.md): isotonic on training OOF; Brier 0.00497 → 0.00473, ranking unchanged |
| Next · Real-world data | [08](docs/08_real_world_data_strategy.md): public dirty data and a real partner |

## Stack, and why each piece is here

| Layer | Tool | Role |
|---|---|---|
| Data contract | **SQL on DuckDB** ([sql/contract.sql](sql/contract.sql)) | 11 checks on schema, labels, ranges and missingness, queried straight from the compressed files. The test set is exposed without its labels |
| Modelling | **Python**: pandas, scikit-learn, **LightGBM** | Fold-safe features, nested cost CV, gradient boosting |
| Decision | Cost-optimal threshold (exact search over all cuts) | Turns scores into the check / no-check rule |
| Explanations | LightGBM contributions (`pred_contrib`) | Readings that pushed each truck's score |
| Serving | **FastAPI** + **Docker** ([service.py](src/aps_intel/service.py)) | `/score` returns score, decision, calibrated risk and drivers per truck; `/health` returns the model hash and cost matrix |
| Monitoring | PSI, binomial workshop-load band, schema checks ([monitor.py](src/aps_intel/monitor.py)) | `/monitor` flags drift, missing data and unexpected workshop load against the training reference |
| Decision support | **Streamlit** + Altair ([dashboard/app.py](dashboard/app.py)) | Enter your own costs and fleet size; the threshold is re-chosen on training data and its test-set consequences shown |
| Quality gate | **pytest** + **GitHub Actions** | Data integrity, sealed holdout, cost optimality, service, dashboard and Docker smoke tests |

## Reproduce

```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
export PYTHONPATH=src                                   # Windows PowerShell: $env:PYTHONPATH="src"
python -B -m aps_intel.audit                            # phase 1
python -B -m aps_intel.contract                         # SQL data contract
python -B -m pytest -q                                  # all tests
python -B -m aps_intel.final --replay                   # re-verify the final cost from stored scores
python -B -m aps_intel.stress                           # stress test with the frozen rule
python -B -m aps_intel.calibration                      # isotonic recalibration (training OOF only)
```

Phases 3–5 and 7 re-run with `python -B -m aps_intel.{baseline,candidates,tuning,analysis}` (minutes to about an hour on two cores). `aps_intel.final` without `--replay` refuses to run again by design.

**Service**

```bash
docker build -t aps-triage . && docker run -p 8000:8000 aps-triage
curl -X POST "localhost:8000/score?explain=3" -H "content-type: application/json" \
  -d '{"trucks":[{"readings":{"aa_000":76698,"ci_000":5520.0}}]}'
```

**Dashboard**

```bash
pip install -r requirements-dashboard.txt
streamlit run dashboard/app.py
```

## Repository map

```text
data/raw/          official files (gzip, SHA256-verified) and license notice
sql/               DuckDB data contract
src/aps_intel/     data, audit, cost, features, cv, baseline, candidates, tuning, final, analysis, service
dashboard/         Streamlit decision dashboard
artifacts/model/   frozen LightGBM pipeline (joblib; load only from a trusted checkout, see SECURITY.md)
reports/           JSON evidence for every phase, test-set scores, figures
docs/              one document per phase and PROJECT_STATE.md
```

## Provenance

This repository continues `steel-plates-quality-intelligence` under a name that matches its content. On 2026-10-15 the history was reorganised into one commit per logical step, in the order the work was done; the commit dates are those of the reorganisation. The original repository keeps the timestamped evidence that the final-evaluation and analysis rules were pushed before the test set was opened (pull request #2, commit `8a43e95` before `efe76df`).

## Skills demonstrated

| Skill | Evidence |
|---|---|
| Bayesian statistics / Estadística bayesiana | `src/aps_intel/alert_calibrator.py`, `src/aps_intel/cost.py` (contracción hacia la tasa global) |
| Model monitoring / Monitoreo de modelos | `src/aps_intel/monitor.py` (banda binomial, ji cuadrada) |
| Predictive maintenance / Mantenimiento predictivo | `src/aps_intel/cost.py` (umbral de menor costo) |
| Machine learning, FastAPI, DuckDB | `src/aps_intel/`, `src/aps_intel/service.py` |
| Data visualization, Git, CI, testing / Visualización de datos, Git, integración continua, pruebas | `dashboard/app.py`, `.github/workflows/`, `tests/` |

## License and citation

Code: [Apache-2.0](LICENSE). Data: Scania CV AB via the UCI Machine Learning Repository, [doi:10.24432/C51S51](https://doi.org/10.24432/C51S51). UCI lists CC BY 4.0; the files carry a GPL-3.0 notice. Both are kept, see [NOTICE](NOTICE). Cite this repository with [CITATION.cff](CITATION.cff).

---

**Jesús R. L. González** · Data Scientist · Manufacturing operations and quality
