# KP26 World Ledger: calibration vs baselines + uncertainty intervals.
# Author: KEYUR SHAILESHKUMAR PATEL. SPDX-License-Identifier: AGPL-3.0-only
"""Calibration scoring. No probability is issued today (forecast report:
sealed 0, probabilities 0); this module scores any future sealed cohort
against the no-change baseline with Wilson uncertainty intervals.
Run A honest null is preserved as the worked example."""
import math

RUN_A = {"label": "Run A exploratory till 2022 (honest null)",
         "no_change_wins": 54, "drift_wins": 5, "ties": 1, "n": 60}


def wilson(k: int, n: int, z: float = 1.96) -> tuple:
    if n == 0:
        return (0.0, 1.0)  # unknown, widest interval - never a point claim
    p, d = k / n, 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    m = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - m), min(1.0, c + m))


def brier(probabilities, outcomes) -> float:
    if not probabilities or len(probabilities) != len(outcomes):
        raise ValueError("need equal non-empty probabilities/outcomes")
    return sum((p - o) ** 2 for p, o in zip(probabilities, outcomes)) / len(outcomes)


def calibration_report(probabilities=(), outcomes=()) -> dict:
    lo, hi = wilson(RUN_A["drift_wins"], RUN_A["n"])
    rep = {"run_a": {**RUN_A, "drift_win_rate": RUN_A["drift_wins"] / RUN_A["n"],
                     "drift_win_rate_wilson95": [round(lo, 4), round(hi, 4)],
                     "verdict": "no-change baseline wins; drift not supported"},
           "sealed_forecasts": 0, "probabilities_issued": 0,
           "status": "not issued - readiness gate has not passed"}
    if probabilities:
        rep["brier"] = brier(list(probabilities), list(outcomes))
        rep["brier_baseline_no_change"] = brier([0.5] * len(probabilities),
                                                list(outcomes))
    return rep
