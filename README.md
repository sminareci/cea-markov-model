# Cost-Effectiveness of Colorectal Cancer Screening — Markov Cohort Model

## Executive summary 

**Bottom line:** Under base-case assumptions, a colorectal cancer screening program saves money and adds healthy life years compared with no screening — but the conclusion flips under plausible changes in cancer incidence and costs.

- **Question:** From a US payer's perspective, is colorectal cancer screening worth paying for compared with no screening?
- **What we did:** We built a simple 3-state model (Healthy → Cancer → Dead) that follows a group of patients over 20 years, one year at a time, tracking costs and quality-adjusted life years (QALYs — a standard health-economics way to count "years of life, weighted by quality"). We tested how sensitive the answer is to each assumption one at a time, and also ran 1,000 simulations drawing all assumptions from plausible ranges.
- **What we found:** In the base case, screening costs about $282 less per patient and adds about 0.25 QALYs. That's a "dominant" result — better health at lower cost. The answer is most sensitive to how often unscreened people get cancer, how much screening costs, and how much cancer treatment costs. Across 1,000 simulations, screening was cost-effective about 77% of the time at a $50,000-per-QALY willingness-to-pay threshold, and about 85% of the time at $150,000.
- **What it means:** Screening is attractive when local cancer incidence and treatment costs are in the middle of the plausible range — and the decision should hinge on those local parameters, not on the base case alone. Where incidence is low or screening is expensive, the economics can flip.
- **Confidence and caveats:** This is a simplified teaching model with illustrative parameters and a 3-state structure. It is not a formal HTA submission, and the numbers should not be used to make real coverage decisions.

## Business question
Is a colorectal cancer screening program cost-effective compared with no screening, from a US payer (Medicare) perspective?

## Model
- **Structure:** 3-state Markov cohort model (Healthy → Cancer → Dead)
- **Cycle length:** 1 year
- **Time horizon:** 20 years
- **Discount rate:** 3% per year for costs and QALYs
- **Perspective:** US payer (Medicare)
- **Starting cohort:** all patients begin in Healthy

## Parameters
All parameter values are illustrative, in `src/params.py`, and centered on commonly cited published ranges. They are **not** sourced from a specific trial or claims analysis — this is a teaching model, not a formal HTA submission.

| Parameter | Base value | Range used in one-way SA |
|---|---|---|
| P(Healthy → Cancer), screened | 0.002 /yr | 0.001–0.003 |
| P(Healthy → Cancer), unscreened | 0.005 /yr | 0.003–0.008 |
| P(Cancer → Dead) | 0.20 /yr | 0.15–0.25 |
| P(Healthy → Dead) | 0.005 /yr | — |
| Cost: screening | $500 /yr | $300–$800 |
| Cost: cancer treatment | $50,000 /yr | $30,000–$80,000 |
| Utility: Healthy | 1.00 | — |
| Utility: Cancer | 0.70 | 0.55–0.85 |

## Method
- Markov engine (`src/model.py`): row-stochastic transition matrix, cycle loop, discounting, ICER calculation
- One-way sensitivity analysis (`src/sensitivity.py`): each parameter varied across its range, holding others at base case; tornado diagram
- Probabilistic sensitivity analysis (`src/psa.py`): 1,000 Monte Carlo draws from Beta (probabilities, utilities) and Gamma (costs) distributions; CEAC curve

## Key findings

### Base case
- **Screened:** cost = $12,401, QALYs = 14.517
- **Unscreened:** cost = $12,683, QALYs = 14.267
- **Incremental:** cost = −$282, QALYs = +0.251
- **ICER = −$1,124 per QALY**

Under the base-case parameters, screening is **dominant**: it both saves money and gains QALYs. The cost saving arises because preventing cancers avoids expensive treatment ($50k/year); the QALY gain arises because screening shifts some patients from the Cancer state (QALY 0.70) to Healthy (QALY 1.00).

### One-way sensitivity analysis
The base-case "dominant" result is **not robust** — small parameter changes can flip the sign of the ICER:

| Parameter | ICER at low | ICER at high | Range |
|---|---:|---:|---:|
| P(Healthy → Cancer), unscreened | +$55,478 | −$15,139 | 70,617 |
| Cost: cancer treatment | +$10,842 | −$19,073 | 29,915 |
| Cost: screening | −$12,640 | +$16,151 | 28,791 |
| P(Healthy → Cancer), screened | −$8,307 | +$13,187 | 21,495 |
| P(Cancer → Dead) | −$7,607 | +$3,025 | 10,632 |
| Utility: Cancer | −$1,031 | −$1,235 | 203 |

The **unscreened incidence** is the single most influential parameter: at low incidence (0.003/yr), screening is no longer cost-saving and the ICER rises to +$55,478/QALY. The **cost of cancer treatment** and **cost of screening** also flip the sign at their extremes. Utility of cancer (QALY_CANCER) has a small effect — the result is driven mostly by cost avoidance, not by QALY gains.

### Probabilistic sensitivity analysis (1,000 simulations)
- Mean incremental cost: **−$39**
- Mean incremental QALY: **+0.241**
- Mean ICER (ratio of means): **−$161 per QALY**
- Probability cost-effective:
  - **76.6%** at $50,000/QALY
  - **82.5%** at $100,000/QALY
  - **85.0%** at $150,000/QALY

The probability cost-effective never reaches 100% because in a subset of simulations — low unscreened incidence, high screening cost, low cancer treatment cost — screening is *worse* than no screening. That's an honest feature of the model: it responds to parameter uncertainty rather than assuming the base-case result.

## Figures

![Tornado diagram](outputs/figures/tornado.png)
![CEAC curve](outputs/figures/ceac.png)

## How to run
```
pip install -r requirements.txt
python3 src/model.py
python3 src/sensitivity.py
python3 src/psa.py
```

## Files
- `src/params.py` — model parameters and sensitivity ranges
- `src/model.py` — 3-state Markov engine, discounting, ICER calculation
- `src/sensitivity.py` — one-way sensitivity analysis, tornado diagram
- `src/psa.py` — 1,000-draw Monte Carlo PSA, CEAC curve
- `outputs/figures/tornado.png` — one-way sensitivity tornado diagram
- `outputs/figures/ceac.png` — cost-effectiveness acceptability curve
- `outputs/psa_results.csv` — per-simulation PSA results (1,000 rows)

## Limitations
- **Illustrative parameters.** Values are plausible published ranges, not sourced from a specific trial, claims analysis, or HTA submission. This is a teaching model, not a formal cost-effectiveness conclusion.
- **Simplified model structure.** 3 states (Healthy, Cancer, Dead) collapses stages, screening adherence, and treatment pathways. A real CEA of colorectal cancer screening would include adenoma states, stage-specific cancer states, and screening-specific test characteristics (sensitivity, specificity).
- **No age stratification.** Real models stratify by age because both incidence and mortality rise sharply with age.
- **Independent PSA draws.** Parameters are sampled independently (no correlation between incidence and case fatality, or between costs and utilities). A formal PSA would specify joint distributions with correlations.
- **PSA distributions are centered near base-case values** rather than derived from published uncertainty — the CEAC is illustrative of the model's sensitivity, not a formal probabilistic result.
- **No half-cycle correction.** Costs and QALYs are accrued at the start of each cycle. With a 1-year cycle and a 20-year horizon, this is a minor simplification but worth noting.
