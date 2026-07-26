"""Retrospective design-audit calculations for minimum detectable effects."""

from __future__ import annotations

import pandas as pd
from scipy.stats import norm
from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.proportion import proportion_effectsize

from experiment_analytics.config import ALPHA, CONTROL_ARM, POWER, TREATMENT_ARMS


def _binary_mde(baseline: float, n_treatment: int, n_control: int, alpha: float) -> float:
    ratio = n_treatment / n_control
    solver = NormalIndPower()
    low, high = 0.0, min(0.25, 1 - baseline - 1e-6)
    for _ in range(80):
        middle = (low + high) / 2
        effect_size = abs(proportion_effectsize(baseline + middle, baseline))
        achieved = solver.power(
            effect_size=effect_size,
            nobs1=n_control,
            alpha=alpha,
            ratio=ratio,
            alternative="two-sided",
        )
        if achieved < POWER:
            low = middle
        else:
            high = middle
    return high


def design_audit(frame: pd.DataFrame) -> pd.DataFrame:
    """Calculate 80% power MDEs using observed arm sizes and control dispersion."""
    control = frame[frame["exposure"] == CONTROL_ARM]
    rows = []
    conservative_alpha = ALPHA / len(TREATMENT_ARMS)
    for arm in TREATMENT_ARMS:
        n_treatment = int((frame["exposure"] == arm).sum())
        n_control = len(control)
        spend_standard_error = control["spend"].std(ddof=1) * (
            (1 / n_treatment + 1 / n_control) ** 0.5
        )
        spend_mde = (
            norm.ppf(1 - conservative_alpha / 2) + norm.ppf(POWER)
        ) * spend_standard_error
        conversion_baseline = float(control["conversion"].mean())
        rows.extend(
            [
                {
                    "comparison": f"{arm} vs {CONTROL_ARM}",
                    "metric": "spend",
                    "baseline": float(control["spend"].mean()),
                    "mde_absolute": float(spend_mde),
                    "alpha_for_planning": conservative_alpha,
                    "target_power": POWER,
                },
                {
                    "comparison": f"{arm} vs {CONTROL_ARM}",
                    "metric": "conversion",
                    "baseline": conversion_baseline,
                    "mde_absolute": _binary_mde(
                        conversion_baseline, n_treatment, n_control, conservative_alpha
                    ),
                    "alpha_for_planning": conservative_alpha,
                    "target_power": POWER,
                },
            ]
        )
    return pd.DataFrame(rows)
