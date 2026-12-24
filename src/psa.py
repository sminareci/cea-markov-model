"""Probabilistic sensitivity analysis and CEAC curve."""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
import params as P
import model as M

np.random.seed(42)
N_SIM = 1000
WTP_THRESHOLDS = [50_000, 100_000, 150_000]


def sample_params():
    """Draw one set of parameters from plausible distributions.

    Probabilities and utilities: Beta distributions centered near base-case values.
    Costs: Gamma distributions centered near base-case values.
    """
    return {
        "P_HEALTHY_TO_CANCER_SCREENED":   np.random.beta(2, 998),
        "P_HEALTHY_TO_CANCER_UNSCREENED": np.random.beta(5, 995),
        "P_CANCER_TO_DEAD":               np.random.beta(20, 80),
        "P_HEALTHY_TO_DEAD":              np.random.beta(5, 995),
        "COST_SCREENING":                 np.random.gamma(shape=25, scale=20),
        "COST_CANCER_TREATMENT":          np.random.gamma(shape=25, scale=2000),
        "QALY_CANCER":                    np.random.beta(7, 3),
    }


def main():
    param_names = list(sample_params().keys())
    originals = {k: getattr(P, k) for k in param_names}

    rows = []
    for i in range(N_SIM):
        sampled = sample_params()
        for name, value in sampled.items():
            setattr(P, name, value)
        c_scr, q_scr = M.run_model(screened=True)
        c_uns, q_uns = M.run_model(screened=False)
        rows.append({
            "sim": i,
            "inc_cost": c_scr - c_uns,
            "inc_qaly": q_scr - q_uns,
            **sampled,
        })

    for name, value in originals.items():
        setattr(P, name, value)

    df = pd.DataFrame(rows)
    out_csv = Path(__file__).resolve().parent.parent / "outputs" / "psa_results.csv"
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out_csv, index=False)
    print(f"Saved {out_csv} ({len(df)} simulations)")

    inc_cost = df["inc_cost"].to_numpy()
    inc_qaly = df["inc_qaly"].to_numpy()

    print(f"\nMean incremental cost: ${inc_cost.mean():,.0f}")
    print(f"Mean incremental QALY: {inc_qaly.mean():.3f}")
    print(f"Mean ICER (ratio of means): ${inc_cost.mean() / inc_qaly.mean():,.0f} per QALY")

    print("\nProbability cost-effective by WTP threshold:")
    for wtp in WTP_THRESHOLDS:
        p_ce = float(np.mean(inc_qaly * wtp - inc_cost > 0))
        print(f"  ${wtp:>7,}/QALY: {p_ce:.1%}")

    thresholds = np.linspace(0, 200_000, 200)
    prob_ce = [(inc_qaly * t - inc_cost > 0).mean() for t in thresholds]

    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    ax.plot(thresholds, prob_ce, color="#2166ac", linewidth=2)
    for wtp in WTP_THRESHOLDS:
        ax.axvline(wtp, color="grey", linestyle="--", alpha=0.5)
    ax.set_xlabel("Willingness-to-pay threshold ($ per QALY)")
    ax.set_ylabel("Probability cost-effective")
    ax.set_title("Cost-effectiveness acceptability curve (CEAC)")
    ax.set_ylim(0, 1.05)
    ax.grid(alpha=0.3)
    plt.tight_layout()

    out_fig = Path(__file__).resolve().parent.parent / "outputs" / "figures" / "ceac.png"
    out_fig.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out_fig, dpi=150)
    print(f"\nSaved {out_fig}")


if __name__ == "__main__":
    main()