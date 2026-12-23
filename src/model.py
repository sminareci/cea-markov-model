"""3-state Markov cohort model for a simplified colorectal cancer screening CEA."""
import numpy as np
import params as P


def transition_matrix(screened: bool) -> np.ndarray:
    """Build the 3x3 row-stochastic transition matrix (rows = from, cols = to)."""
    p_cancer = (P.P_HEALTHY_TO_CANCER_SCREENED if screened
                else P.P_HEALTHY_TO_CANCER_UNSCREENED)
    p_bg = P.P_HEALTHY_TO_DEAD
    p_cd = P.P_CANCER_TO_DEAD

    M = np.zeros((P.N_STATES, P.N_STATES))
    M[P.STATE_HEALTHY, P.STATE_HEALTHY] = 1.0 - p_cancer - p_bg
    M[P.STATE_HEALTHY, P.STATE_CANCER] = p_cancer
    M[P.STATE_HEALTHY, P.STATE_DEAD] = p_bg
    M[P.STATE_CANCER, P.STATE_CANCER] = 1.0 - p_cd
    M[P.STATE_CANCER, P.STATE_DEAD] = p_cd
    M[P.STATE_DEAD, P.STATE_DEAD] = 1.0
    return M


def run_model(screened: bool, return_trace: bool = False):
    """Run the Markov cohort for HORIZON_YEARS cycles.

    Reads parameters dynamically so sensitivity analysis works correctly.
    """
    M = transition_matrix(screened)
    state = np.array([1.0, 0.0, 0.0])

    costs = np.array([P.COST_HEALTHY, P.COST_CANCER_TREATMENT, P.COST_DEAD])
    qalys = np.array([P.QALY_HEALTHY, P.QALY_CANCER, P.QALY_DEAD])
    if screened:
        costs[P.STATE_HEALTHY] += P.COST_SCREENING

    total_cost = 0.0
    total_qaly = 0.0
    trace = []

    for t in range(P.HORIZON_YEARS):
        disc = 1.0 / (1.0 + P.DISCOUNT_RATE) ** t
        cycle_cost = float(state @ costs)
        cycle_qaly = float(state @ qalys)
        total_cost += cycle_cost * disc
        total_qaly += cycle_qaly * disc
        if return_trace:
            trace.append({
                "cycle": t,
                "state": state.copy(),
                "cost": cycle_cost,
                "qaly": cycle_qaly,
            })
        state = state @ M

    if return_trace:
        return total_cost, total_qaly, trace
    return total_cost, total_qaly


def icer(cost_int: float, qaly_int: float,
         cost_comp: float, qaly_comp: float) -> float:
    """Incremental cost-effectiveness ratio (intervention vs comparator)."""
    dc = cost_int - cost_comp
    dq = qaly_int - qaly_comp
    return dc / dq if dq != 0 else float("inf")


if __name__ == "__main__":
    c_scr, q_scr = run_model(screened=True)
    c_uns, q_uns = run_model(screened=False)

    print(f"Screened:   cost = ${c_scr:>12,.0f}   QALYs = {q_scr:6.3f}")
    print(f"Unscreened: cost = ${c_uns:>12,.0f}   QALYs = {q_uns:6.3f}")
    print()
    print(f"Incremental cost:  ${c_scr - c_uns:>12,.0f}")
    print(f"Incremental QALYs: {q_scr - q_uns:>12.3f}")
    print(f"ICER: ${icer(c_scr, q_scr, c_uns, q_uns):,.0f} per QALY")