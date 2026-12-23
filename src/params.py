"""Model parameters for a simplified colorectal cancer screening CEA.

All values are illustrative and sourced from commonly cited published ranges.
Replace with specific citations for a formal HTA submission.

Perspective: US payer (Medicare)
Cycle length: 1 year
Time horizon: 20 years
Discount rate: 3% per year for costs and QALYs
"""

# ---------- Model structure ----------
CYCLE_LENGTH_YEARS = 1
HORIZON_YEARS = 20
DISCOUNT_RATE = 0.03

# ---------- States ----------
STATE_HEALTHY = 0
STATE_CANCER = 1
STATE_DEAD = 2
N_STATES = 3

# ---------- Annual transition probabilities ----------
# Healthy -> Cancer (annual incidence, age 50-75 range)
P_HEALTHY_TO_CANCER_SCREENED = 0.002     # ~0.2% per year with screening
P_HEALTHY_TO_CANCER_UNSCREENED = 0.005   # ~0.5% per year without screening

# Cancer -> Dead (annual case fatality, all stages combined)
P_CANCER_TO_DEAD = 0.20

# Healthy -> Dead (background all-cause mortality, age 50-75)
P_HEALTHY_TO_DEAD = 0.005

# ---------- Annual costs (USD) ----------
COST_SCREENING = 500              # average screening program cost per year
COST_CANCER_TREATMENT = 50_000    # annual cancer care cost, avg across stages
COST_HEALTHY = 0
COST_DEAD = 0

# ---------- Utilities (QALY per year in state) ----------
QALY_HEALTHY = 1.0
QALY_CANCER = 0.70                # cancer reduces quality of life
QALY_DEAD = 0.0

# ---------- One-way sensitivity analysis ranges ----------
PARAM_RANGES = {
    "P_HEALTHY_TO_CANCER_SCREENED":   (0.001, 0.003),
    "P_HEALTHY_TO_CANCER_UNSCREENED": (0.003, 0.008),
    "P_CANCER_TO_DEAD":               (0.15, 0.25),
    "COST_SCREENING":                 (300, 800),
    "COST_CANCER_TREATMENT":          (30_000, 80_000),
    "QALY_CANCER":                    (0.55, 0.85),
}