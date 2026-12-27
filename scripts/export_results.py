"""Export the key result tables from the notebook's stored outputs to results/*.csv.

Nothing is recomputed: every number is copied from a table that the notebook printed.
Usage:  python scripts/export_results.py
"""
import csv
from pathlib import Path

from nbtables import cell_tables, load

ROOT = Path(__file__).resolve().parents[1]
NB = load(ROOT / "Hybrid_Energy_Management_EN.ipynb")
OUT = ROOT / "results"

SYSTEMS = {
    "Perfect-information bound (not implementable)": "Perfect-information bound (not implementable)",
    "Reserve rule + PPO": "Reserve rule + PPO",
    "Reserve rule, wide search": "Reserve rule, wide search",
    "MPC (28-day profile, without RL)": "MPC (28-day profile, no RL)",
    "Time-aware reserve rule": "Time-aware reserve rule",
    "MPC (profile) + PPO": "MPC (28-day profile) + PPO",
    "MPC, wide search": "MPC, wide search",
    "MPC, wide search + PPO": "MPC, wide search + PPO",
    "MPC (neural forecast, without RL)": "MPC (neural forecast, no RL)",
    "Hierarchical MPC + PPO (4 hours)": "Hierarchical MPC + PPO (hybrid)",
    "Rebuilt B2 (UCI)": "B2: MPC + residual PPO (tuned on UCI)",
    "Reserve rule (UCI tuning)": "Reserve rule (tuned on UCI)",
    "MPC of B2, without RL (UCI)": "B2's MPC without RL (tuned on UCI)",
    "Adaptive rule": "Adaptive rule",
    "Fixed peak target": "Fixed peak target",
    "Adaptive rule (UCI tuning)": "Adaptive rule (tuned on UCI)",
    "Without battery": "No battery",
}
SEALED = {
    "R. Perfect information (lower bound)": "Perfect-information bound (not implementable)",
    "1. Adaptive rule": "Adaptive rule",
    "4. LightGBM + PPO": "LightGBM + PPO",
    "2. PPO – no forecast": "PPO without forecast",
    "3. TCN + PPO": "TCN + PPO",
    "Fixed rule": "Fixed rule",
    "7. Peak-focused TCN + PPO": "Peak-focused TCN + PPO (hybrid at that stage)",
    "6. Calibrated TCN + PPO": "Calibrated TCN + PPO",
    "R. PPO – perfect forecast": "PPO with perfect forecast (reference)",
    "MPC + calibrated 90%, peak target": "MPC, calibrated 90% quantile, peak target",
    "MPC + point, peak target": "MPC, point forecast, peak target",
    "5. TCN + TQC": "TCN + TQC",
    "R. MPC + perfect 15-min forecast*": "MPC with perfect 15-min forecast (reference)",
    "No battery": "No battery",
    "MPC + point forecast": "MPC, point forecast",
}
COMPARISONS = {
    "Hybrid − MPC (contribution of RL)": "Hybrid - MPC without RL",
    "Hybrid − reserve rule": "Hybrid - reserve rule",
    "Hybrid − rebuilt B2": "Hybrid - B2",
    "MPC − reserve rule (contribution of the forecast)": "MPC without RL - reserve rule",
}
DATA = {
    "REFIT, phase 5 · active": "REFIT, phase 5 (17 homes, active power)",
    "REFIT, phase 6 · active": "REFIT, phase 6 (17 homes, active power)",
    "IDEAL R · real": "IDEAL R (8 homes, real power)",
    "IDEAL S · apparent": "IDEAL S (51 homes, apparent power)",
}
HYBRID = {"B2": "B2: MPC + residual PPO", "Hierarchical MPC + PPO": "Hierarchical MPC + PPO"}
COHORT = {"R": "IDEAL R (8 homes, real power)", "S": "IDEAL S (51 homes, apparent power)"}


def write(name, header, rows):
    OUT.mkdir(exist_ok=True)
    with open(OUT / name, "w", newline="", encoding="utf-8") as f:
        csv.writer(f, lineterminator="\n").writerows([header] + rows)
    print(f"{name}: {len(rows)} rows")


def column(table, label):
    return table["head"][0].index(label)


def num(x):
    return "" if x == "–" else x.replace("+", "")


# Section 98: zero-shot cost and saving
rows = []
for k, t in zip("RS", cell_tables(NB, "51c5a786")):
    c, s, sd, w = (column(t, x) for x in ("Cost (€/month)", "Saving (%)", "± seed", "Homes cheaper than no battery"))
    rows += [[COHORT[k], SYSTEMS[r[0]], num(r[c]), num(r[sd]), num(r[s]), num(r[w])] for r in t["body"]]
write("ideal_zero_shot.csv", ["cohort", "system", "cost_eur_per_month", "seed_sd", "saving_pct", "homes_cheaper_than_no_battery"], rows)

# Section 99: registered decision tests
rows = []
for k, t in zip("RS", cell_tables(NB, "65bb7867")):
    ix = [column(t, x) for x in ("Difference (€/month)", "95% CI low", "95% CI high", "90% CI low", "90% CI high", "Cheaper homes", "p", "Holm p", "p (TOST)", "Equivalent")]
    rows += [[COHORT[k], COMPARISONS[r[0]]] + [num(r[i]) for i in ix] for r in t["body"]]
write("ideal_registered_tests.csv", ["cohort", "comparison", "difference_eur_per_month", "ci95_low", "ci95_high", "ci90_low", "ci90_high", "homes_cheaper", "p", "p_holm", "p_tost", "equivalent_within_0.25"], rows)

# Section 99.1: post-delivery audit of the bootstrap assumptions
t = cell_tables(NB, "b991-code")[0]
head = {"Difference (€/month)": "difference_eur_per_month", "Registered (independent seeds): 90% CI": "ci90_registered", "Shared seeds: 90% CI": "ci90_shared_seed",
        "Shared seeds + shared calendar months: 90% CI": "ci90_shared_seed_and_calendar", "Equivalent in all three": "equivalent_in_all_three", "95% CI contains 0 in all three": "ci95_contains_0_in_all_three", "Common seed effect, p": "common_seed_effect_p"}
write("ideal_bootstrap_audit.csv", ["cohort", "comparison", *head.values()], [[COHORT[r[0]], COMPARISONS[r[1]]] + [r[column(t, h)] for h in head] for r in t["body"]])

# Section 109: hybrid versus the references on every data set (unadjusted, descriptive)
t = cell_tables(NB, "44c41696")[2]
write("hybrid_differences_all_datasets.csv", ["comparison", "data", "hybrid", "difference_eur_per_month", "ci95_low", "ci95_high", "homes_cheaper", "p_unadjusted", "equivalent_within_0.25"],
      [[COMPARISONS[r[0]], DATA[r[1]], HYBRID[r[2]]] + [num(x) for x in r[3:]] for r in t["body"]])

# Section 46.2: sealed UCI test, opened once
t = cell_tables(NB, "p2-c-test-ctrl")[0]
c, s = column(t, "Total (€)"), column(t, "Saving (%)")
write("uci_sealed_test.csv", ["system", "total_eur", "total_seed_sd", "saving_pct", "saving_seed_sd"], [[SEALED[r[0]], *r[c].split(" ± "), *r[s].split(" ± ")] for r in t["body"]])

# Section 97: zero-shot forecast accuracy (kW for R, kVA for S; means over homes)
t = cell_tables(NB, "f34b0259")[0]
ix = [column(t, x) for x in ("MAE", "RMSE", "R²", "Coverage 80%", "MAE, profile", "RMSE, profile")]
write("ideal_forecast.csv", ["cohort", "unit", "nn_mae", "nn_rmse", "nn_r2", "nn_coverage80_pct", "profile_mae", "profile_rmse"],
      [[COHORT[r[0][7]], "kW" if r[0][7] == "R" else "kVA"] + [r[i] for i in ix] for r in t["body"] if r[1] == "average"])
