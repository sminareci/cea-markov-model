"""One-way sensitivity analysis and tornado diagram."""
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
import params as P
import model as M


def compute_icer():
    c_scr, q_scr = M.run_model(screened=True)
    c_uns, q_uns = M.run_model(screened=False)
    return M.icer(c_scr, q_scr, c_uns, q_uns)


def main():
    base_icer = compute_icer()
    print(f"Base-case ICER: ${base_icer:,.0f} per QALY\n")

    results = []
    for name, (low, high) in P.PARAM_RANGES.items():
        original = getattr(P, name)
        setattr(P, name, low)
        icer_low = compute_icer()
        setattr(P, name, high)
        icer_high = compute_icer()
        setattr(P, name, original)
        results.append({
            "parameter": name,
            "low_value": low,
            "high_value": high,
            "icer_at_low": icer_low,
            "icer_at_high": icer_high,
            "range": abs(icer_high - icer_low),
        })

    results.sort(key=lambda r: r["range"], reverse=True)

    print(f"{'Parameter':35s} {'ICER@low':>14s} {'ICER@high':>14s} {'Range':>14s}")
    print("-" * 80)
    for r in results:
        print(f"{r['parameter']:35s} {r['icer_at_low']:>14,.0f} {r['icer_at_high']:>14,.0f} {r['range']:>14,.0f}")

    fig, ax = plt.subplots(figsize=(9, 5))
    ypos = np.arange(len(results))
    for i, r in enumerate(results):
        ax.barh(i, r["icer_at_high"] - base_icer, left=base_icer, height=0.6,
                color="#2166ac", alpha=0.75)
        ax.barh(i, r["icer_at_low"] - base_icer, left=base_icer, height=0.6,
                color="#b2182b", alpha=0.75)
    ax.axvline(base_icer, color="black", linestyle="--",
               label=f"Base case: ${base_icer:,.0f}")
    ax.set_yticks(ypos)
    ax.set_yticklabels([r["parameter"] for r in results])
    ax.set_xlabel("ICER ($ per QALY)")
    ax.set_title("One-way sensitivity analysis — tornado diagram")
    ax.legend(loc="lower right")
    ax.invert_yaxis()
    plt.tight_layout()

    out_path = Path(__file__).resolve().parent.parent / "outputs" / "figures" / "tornado.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out_path, dpi=150)
    print(f"\nSaved {out_path}")


if __name__ == "__main__":
    main()