# Hybrid Smart-Home Energy Management with Neural Forecasting, MPC and Reinforcement Learning

A home battery is controlled to lower a **simulated** electricity bill made of day/night energy prices and a monthly peak charge. The project joins a quantile neural network, conformal calibration, explicit model predictive control (MPC) and a PPO agent in one system, then tests that system against strong and simple alternatives on homes it has never seen.

The repository is written for data scientists, machine-learning engineers and researchers who want a worked example of a fair evaluation: tuned baselines, an RL-free twin of the hybrid, a protocol locked before the data were downloaded, equivalence tests, and negative results that are reported in full.

**Main finding: the hybrid is not shown to be better.** On 59 unseen homes, the hybrid, the same MPC without reinforcement learning (RL), and a rule with no forecast and no learning are practically equivalent (within ±0.25 €/month). The simple rule is the practical recommendation.

![Architecture of the hybrid system](assets/architecture.png)

## Results

### Independent validation (IDEAL, no retraining on these homes)

The protocol was locked before the data were downloaded.

| System | Cohort R: 8 homes, **real power** (primary) | Cohort S: 51 homes, **apparent power** (replication) |
|---|---|---|
| No battery | 41.747 €/month | 54.746 €/month |
| **Time-aware reserve rule** (no forecast, no RL) | **36.912** (11.58% saving) | **49.437** (9.70%) |
| MPC with neural forecast, no RL | 36.943 (11.51%) | 49.462 (9.65%) |
| Hybrid: hierarchical MPC + PPO | 36.958 (11.47%) | 49.465 (9.65%) |
| Hybrid − reserve rule | +0.046 (Holm-adjusted p = 0.56) | +0.028 (Holm-adjusted p = 1.0) |
| Hybrid − MPC without RL | +0.015 (Holm-adjusted p = 0.80) | +0.002 (Holm-adjusted p = 1.0) |

All three systems were cheaper than having no battery in all 59 homes. Investment cost is not included.

![Savings on the IDEAL homes](assets/savings_ideal.png)

### The hybrid against its references on each multi-home data set

![Differences with 95% confidence intervals](assets/equivalence.png)

The ±0.25 €/month equivalence criterion was met in seven of these eight comparisons. The exception is B2 against the reserve rule in REFIT phase 5, where the interval is too wide to show equivalence or superiority.

### Sealed test: a simple rule won

The last 5% of the UCI data (72 days) was opened **once**. A rule without learning saved 6.23%; the hybrid of that stage (TCN + PPO) saved 5.53 ± 0.82%. The final hierarchical hybrid was developed later and was **not** evaluated on this test.

![Sealed UCI test](assets/sealed_test.png)

### Other findings, including negative ones

- **Better forecasts did not lower the bill.** The network had a lower MAE than a 28-day profile in 59 of 59 homes and a lower RMSE in 55 of 59, but R² is low: 0.11 (R) and 0.15 (S).
- **In cohort S, the hybrid was significantly more expensive than the reserve rule** under a flat tariff (+0.077 €/month) and under doubled battery wear cost (+0.058 €/month).
- **RL had a small detectable effect in one secondary comparison:** on top of a more widely tuned MPC in cohort S (−0.031 €/month). It is far below the ±0.25 € margin, and it did not appear in cohort R.
- **The system transfers.** On 17 REFIT homes, the UCI-tuned hybrid (B2) saved 9.15% on average without retraining. The contribution of RL was not proven there either.

The tables behind these figures are in [`results/`](results).

## How it works

1. A **quantile neural network** forecasts the next 24 hours (96 slots × 7 quantiles).
2. **Conformal calibration** corrects the quantiles using the previous 56 days only.
3. **Explicit MPC** turns the forecast into an energy reserve and a grid-power target every 15 minutes.
4. A **PPO agent** adjusts the MPC settings every 4 hours. With a zero action the system is exactly the MPC, so the effect of RL can be measured separately.

The **time-aware reserve rule** keeps the same controller but replaces the forecast-based reserve with a simple function of the time of day.

The full equations, including the month-end settlement of stored energy and the MPC constraints, are in section 110 of the notebook.

## Data

| Data set | Homes used | Measured quantity | Role | Licence |
|---|---|---|---|---|
| [UCI Household Power](https://doi.org/10.24432/C58K54) | 1 | Active power (kW) | Development and sealed test | CC BY 4.0 |
| [REFIT, cleaned](https://doi.org/10.1038/sdata.2016.122) | 17 | Active power (W) | External validation, multi-home training | CC BY 4.0 |
| [IDEAL](https://doi.org/10.7488/ds/2836) | 59 | Real power (8 homes), apparent power (51 homes) | Independent validation | CC BY 4.0 |

Raw data are not in this repository. Download steps, checkpoints and citations are in [docs/DATA_AND_CHECKPOINTS.md](docs/DATA_AND_CHECKPOINTS.md).

## Running the project

**To read it, nothing needs to run.** The notebook already contains every output and figure. It is large, so if GitHub does not display it, open it in VS Code, Jupyter or [nbviewer](https://nbviewer.org).

> **The checkpoints are not published yet.** They are planned for Zenodo, and the link will be added here and in [docs/DATA_AND_CHECKPOINTS.md](docs/DATA_AND_CHECKPOINTS.md).

| What you can do | Repository only | With UCI data and checkpoints |
|---|---|---|
| Read the study with all outputs and figures | Yes | Yes |
| Inspect the full code and the result tables | Yes | Yes |
| Redraw the README figures, re-export the CSV tables | Yes | Yes |
| Run the notebook from start to end | **No:** it stops when a checkpoint is missing | Yes, about 7 minutes |
| Load the trained networks and agents | **No** | Yes |

**To reproduce the stored results** (no training, checkpoints required):

```bash
git clone https://github.com/ahmedfathygomaa/hybrid-energy-management.git
cd hybrid-energy-management
python -m venv .venv                      # Python 3.10
source .venv/bin/activate                 # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Put the UCI text file and the checkpoints next to the notebook, then:
python scripts/verify_files.py            # checks presence and SHA-256
python -m ipykernel install --sys-prefix --name ysa-gpu
jupyter execute Hybrid_Energy_Management_EN.ipynb --output=executed
```

You can also open the notebook in Jupyter or VS Code and choose *Run All*. A full run took about 7 minutes with an RTX 4050 and about 9 minutes with the GPU hidden (16 threads, 17 GB RAM).

Forecasts are recomputed during the run, so small differences from the stored outputs are normal. The largest one seen without a GPU was in an exploratory phase 4 table (section 60): B2 minus its own base MPC changed from +0.077 to +0.015 €/month, not significant in either case. The phase 7 tables did not change.

The checkpoints were created with Turkish record names. They are kept byte-identical so that their hashes stay valid, and `compat/checkpoint_strings.json` maps those names to English when the notebook loads them. Keep the `compat` folder next to the notebook.

The default settings do not train anything and do not open the sealed test. **Leave the sealed test closed:** it has been used, and a second look would not be independent evidence.

**To redraw the README figures** from the stored tables: `python scripts/make_figures.py`.

## Repository structure

```text
Hybrid_Energy_Management_EN.ipynb   Full study with all outputs
assets/                             README figures
results/                            Key result tables as CSV, exported from the notebook
scripts/                            Table export, figures, file verification
compat/checkpoint_strings.json      Record-name map used when the checkpoints are loaded
docs/DATA_AND_CHECKPOINTS.md        Data sources, licences, checkpoints
requirements.txt                    Package versions used for the results
```

## Limitations

- **The bills are simulated.** The battery (5 kWh, 2.5 kW), its wear cost and the tariff are assumptions. The load measurements are real.
- **Apparent power is not billed energy.** In cohort S, €/kWh and €/kW prices are applied numerically to kVAh and kVA. The results support comparisons between systems, not absolute savings.
- **The primary cohort has only 8 homes**, and the sealed test covers only 72 days of one home.
- **Metrics use different forecast outputs.** On REFIT (phase 6) and IDEAL, MAE is computed from the calibrated median; RMSE and R² are computed from a separate, uncalibrated point output.
- **Bootstrap assumption.** The registered analysis drew training seeds independently for each home, although the same agents control all homes. An audit with shared seeds and shared calendar months moved the 90% interval limits by at most about 0.02 €/month and changed no conclusion. The registered analysis is unchanged, and the audit is in section 99.1 of the notebook.
- **Scope.** There is no solar generation, dynamic pricing, electric vehicle or export to the grid. RL may be more useful in those settings; this was not tested.

## Use of AI tools

Claude Code (Anthropic) was used extensively in this project: writing and debugging code, running experiments, statistical checks and audits, drafting, editing and translating the notebook text, and preparing this repository, including this README and its figures. Responsibility for the content rests with the project owners.

## Licence

- **Code and text in this repository:** [MIT](LICENSE).
- **Data sets:** not included and not covered by the MIT licence. UCI, REFIT and IDEAL are each published under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The tables, figures and notebook outputs here are derived from them (cleaned, resampled and simulated), so reuse of those results must also credit the sources listed in [docs/DATA_AND_CHECKPOINTS.md](docs/DATA_AND_CHECKPOINTS.md).
- **Python packages:** installed from `requirements.txt`, not redistributed here. Each keeps its own licence.
