# KP26 World Ledger: forecast horizon validation and proper scoring.
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# SPDX-License-Identifier: AGPL-3.0-only
# Dual-licensed: AGPL-3.0-only or commercial (see LICENSE, COMMERCIAL.md).
"""Forecast horizons and scoring against a baseline.

Horizons are 3 and 6 months (fast-effect checks) and 12-60 months
(structural), matching schema/forecast.schema.json. A format demo
carries probability=null and is refused here: only a real, sealed
forecast with a stated probability can be scored. Scores are the
Brier score and the log score (natural log, probability clipped to
[1e-15, 1-1e-15] so a confident miss is heavily penalised but
finite), each also computed for the baseline probability so skill
over the baseline is visible, never hidden.
"""
import math

ALLOWED_MONTHS = (3, 6, 12, 24, 36, 48, 60)
ROLES = {
    3: "early_warning_fast_signals",
    6: "decision_effect_promise_check",
}
STRUCTURAL_ROLE = "structural"
_EPS = 1e-15


def expected_role(months) -> str:
    return ROLES.get(months, STRUCTURAL_ROLE)


def validate_horizon(entry: dict) -> list:
    """Return horizon errors for one forecast entry; empty is valid.
    A demo entry (probability null or demo flag) is an error here,
    because demos must never be scored as forecasts."""
    errors = []
    if entry.get("demo") or entry.get("is_demo"):
        errors.append("demo entry refused: a format demo is not a "
                      "forecast and must not be scored")
    months = entry.get("months")
    if months not in ALLOWED_MONTHS:
        errors.append(f"months must be one of {list(ALLOWED_MONTHS)}, "
                      f"got {months!r}")
    elif entry.get("role") and entry["role"] != expected_role(months):
        errors.append(f"role for {months} months must be "
                      f"{expected_role(months)!r}, got {entry['role']!r}")
    probability = entry.get("probability")
    if probability is None:
        errors.append("probability is null (format demo): refused for "
                      "scoring; a real sealed forecast states a number")
    elif not isinstance(probability, (int, float)) or \
            isinstance(probability, bool) or \
            not 0.0 <= probability <= 1.0:
        errors.append(f"probability must be a number in [0, 1], "
                      f"got {probability!r}")
    if not str(entry.get("outcome", "")).strip():
        errors.append("outcome is empty: a forecast needs a defined, "
                      "checkable outcome")
    if not str(entry.get("falsifier", "")).strip():
        errors.append("falsifier is empty: state what would prove "
                      "this forecast wrong")
    return errors


def _check_probability(p, label):
    if p is None:
        raise ValueError(f"{label} probability is null (demo): refused")
    if not isinstance(p, (int, float)) or isinstance(p, bool) or \
            not 0.0 <= p <= 1.0:
        raise ValueError(f"{label} probability must be in [0, 1], "
                         f"got {p!r}")
    return float(p)


def brier(probability: float, outcome: int) -> float:
    p = _check_probability(probability, "forecast")
    return (p - outcome) ** 2


def log_score(probability: float, outcome: int) -> float:
    """Negative log likelihood; lower is better."""
    p = min(max(_check_probability(probability, "forecast"), _EPS),
            1.0 - _EPS)
    return -(math.log(p) if outcome == 1 else math.log(1.0 - p))


def score_forecast(probability, outcome, baseline_probability=None) -> dict:
    """Score one resolved forecast, with baseline scores when given."""
    if outcome not in (0, 1):
        raise ValueError(f"outcome must be 0 or 1, got {outcome!r}")
    result = {"probability": _check_probability(probability, "forecast"),
              "outcome": outcome,
              "brier": brier(probability, outcome),
              "log_score": log_score(probability, outcome)}
    if baseline_probability is not None:
        base_brier = brier(baseline_probability, outcome)
        result["baseline_probability"] = _check_probability(
            baseline_probability, "baseline")
        result["baseline_brier"] = base_brier
        result["baseline_log_score"] = log_score(
            baseline_probability, outcome)
        result["brier_skill_vs_baseline"] = (
            1.0 - result["brier"] / base_brier if base_brier > 0 else None)
    return result


def score_entries(entries) -> dict:
    """Score resolved entries: each needs probability, outcome_resolved
    (0/1) and optionally baseline_probability and months. Any demo or
    null-probability entry refuses the whole batch, so a demo can
    never slip into a scored record."""
    if not entries:
        raise ValueError("no forecast entries to score")
    scored = []
    for entry in entries:
        errors = validate_horizon(entry)
        if errors:
            raise ValueError("refused forecast entry "
                             f"{entry.get('id', '(no id)')}: "
                             + "; ".join(errors))
        if "outcome_resolved" not in entry:
            raise ValueError(
                f"entry {entry.get('id', '(no id)')} has no "
                "outcome_resolved (0/1): unresolved forecasts are "
                "not scored")
        scored.append(score_forecast(
            entry["probability"], entry["outcome_resolved"],
            entry.get("baseline_probability")))
    n = len(scored)
    summary = {"n": n,
               "mean_brier": sum(s["brier"] for s in scored) / n,
               "mean_log_score": sum(s["log_score"] for s in scored) / n,
               "scores": scored}
    with_baseline = [s for s in scored if "baseline_brier" in s]
    if with_baseline:
        m = len(with_baseline)
        summary["baseline_n"] = m
        summary["mean_baseline_brier"] = (
            sum(s["baseline_brier"] for s in with_baseline) / m)
        summary["mean_baseline_log_score"] = (
            sum(s["baseline_log_score"] for s in with_baseline) / m)
    return summary
