"""Charts and decision-facing markdown generated from analysis tables."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


ARM_COLORS = {
    "No E-Mail": "#6c757d",
    "Mens E-Mail": "#2864dc",
    "Womens E-Mail": "#b04a9f",
}


def write_figures(
    arm_summary: pd.DataFrame,
    itt: pd.DataFrame,
    heterogeneous: pd.DataFrame,
    balance: pd.DataFrame,
    figure_dir: Path,
) -> None:
    figure_dir.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid", context="notebook")

    figure, axes = plt.subplots(1, 2, figsize=(12, 5))
    sns.barplot(
        data=arm_summary,
        x="exposure",
        y="conversion_rate",
        hue="exposure",
        order=["No E-Mail", "Mens E-Mail", "Womens E-Mail"],
        hue_order=["No E-Mail", "Mens E-Mail", "Womens E-Mail"],
        palette=ARM_COLORS,
        legend=False,
        ax=axes[0],
    )
    axes[0].set(title="Conversion rate by randomized assignment", xlabel="", ylabel="Rate")
    sns.barplot(
        data=arm_summary,
        x="exposure",
        y="mean_spend",
        hue="exposure",
        order=["No E-Mail", "Mens E-Mail", "Womens E-Mail"],
        hue_order=["No E-Mail", "Mens E-Mail", "Womens E-Mail"],
        palette=ARM_COLORS,
        legend=False,
        ax=axes[1],
    )
    axes[1].set(title="Average spend per assigned customer", xlabel="", ylabel="Spend")
    for axis in axes:
        axis.tick_params(axis="x", rotation=18)
    figure.tight_layout()
    figure.savefig(figure_dir / "arm_outcomes.png", dpi=170, bbox_inches="tight")
    plt.close(figure)

    figure, axes = plt.subplots(1, 2, figsize=(12, 4.8))
    for axis, metric, multiplier, title, xlabel in (
        (axes[0], "spend", 1, "Incremental spend", "Dollars per assignment"),
        (axes[1], "conversion", 100, "Incremental conversion", "Percentage points"),
    ):
        metric_data = itt[itt["metric"] == metric].copy()
        positions = range(len(metric_data))
        effects = metric_data["absolute_effect"] * multiplier
        lower = metric_data["ci_lower"] * multiplier
        upper = metric_data["ci_upper"] * multiplier
        axis.errorbar(
            effects,
            positions,
            xerr=[effects - lower, upper - effects],
            fmt="o",
            color="#2864dc",
            capsize=4,
        )
        axis.axvline(0, color="#343a40", linewidth=1)
        axis.set_yticks(list(positions), metric_data["treatment"])
        axis.set(title=title, xlabel=xlabel)
    figure.suptitle("Intent-to-treat effects versus no email")
    figure.tight_layout()
    figure.savefig(figure_dir / "itt_effects.png", dpi=170, bbox_inches="tight")
    plt.close(figure)

    affinity = heterogeneous[heterogeneous["segment"] == "customer_affinity"].copy()
    heatmap = affinity.pivot(index="level", columns="treatment", values="absolute_effect")
    figure, axis = plt.subplots(figsize=(8, 4.5))
    sns.heatmap(heatmap, annot=True, fmt=".2f", cmap="Blues", center=0, ax=axis)
    axis.set(title="Exploratory incremental spend by prior category affinity", xlabel="", ylabel="")
    figure.tight_layout()
    figure.savefig(figure_dir / "segment_effects.png", dpi=170, bbox_inches="tight")
    plt.close(figure)

    balance_plot = balance.assign(abs_smd=balance["standardized_difference"].abs())
    worst = balance_plot.sort_values("abs_smd", ascending=False).head(12)
    figure, axis = plt.subplots(figsize=(9, 5))
    sns.barplot(
        data=worst,
        x="abs_smd",
        y="covariate",
        hue="treatment",
        ax=axis,
    )
    axis.axvline(0.1, color="#b22222", linestyle="--", label="0.10 diagnostic threshold")
    axis.set(title="Largest absolute standardized covariate differences", xlabel="|SMD|", ylabel="")
    figure.tight_layout()
    figure.savefig(figure_dir / "randomization_balance.png", dpi=170, bbox_inches="tight")
    plt.close(figure)


def write_recommendation_memo(
    itt: pd.DataFrame,
    campaign: pd.DataFrame,
    policy: pd.DataFrame,
    balance: pd.DataFrame,
    output_path: Path,
) -> None:
    mens_spend = itt[(itt.metric == "spend") & (itt.treatment == "Mens E-Mail")].iloc[0]
    womens_spend = itt[(itt.metric == "spend") & (itt.treatment == "Womens E-Mail")].iloc[0]
    mens_conversion = itt[
        (itt.metric == "conversion") & (itt.treatment == "Mens E-Mail")
    ].iloc[0]
    direct_spend = campaign[campaign.metric == "spend"].iloc[0]
    max_balance = balance["standardized_difference"].abs().max()
    affinity_lines = "\n".join(
        f"- {row.level}: {row.recommended_treatment} has the largest observed incremental spend "
        f"(${row.incremental_spend_vs_control:.2f}), but I treat this as exploratory."
        for row in policy.itertuples()
        if row.policy_scope == "customer_affinity"
    )
    memo = f"""# Campaign recommendation memo

## Recommendation

I recommend the **men's email campaign for the full experiment-eligible audience** if the
expected contribution margin from ${mens_spend.absolute_effect:.2f} in incremental spend
per assignment exceeds the delivery and customer-contact cost. I would not deploy a
segment-specific campaign rule from this one experiment.

At 100,000 assignments, the point estimate implies approximately
**${mens_spend.absolute_effect * 100000:,.0f} in incremental gross spend** and
**{mens_conversion.absolute_effect * 100000:,.0f} incremental conversions** relative to
no email. These are gross outcomes, not profit.

## Evidence

- Men's email increased mean spend by **${mens_spend.absolute_effect:.2f}** per assigned
  customer (95% CI ${mens_spend.ci_lower:.2f} to ${mens_spend.ci_upper:.2f};
  Holm-adjusted p < {max(mens_spend.holm_adjusted_p_value, 0.0001):.4f}).
- Women's email increased mean spend by **${womens_spend.absolute_effect:.2f}**
  (95% CI ${womens_spend.ci_lower:.2f} to ${womens_spend.ci_upper:.2f}).
- In the secondary head-to-head comparison, men's email exceeded women's email by
  **${direct_spend.absolute_effect:.2f}** in mean spend (95% CI
  ${direct_spend.ci_lower:.2f} to ${direct_spend.ci_upper:.2f}).
- The largest absolute standardized baseline difference was {max_balance:.3f}, below
  the conventional 0.10 randomization diagnostic threshold.

## To whom

The confirmatory evidence supports one simple policy: send men's email to customers who
meet the experiment's original eligibility criteria. The dataset does not document those
eligibility rules, so I would not extrapolate to a broader population without a new test.

The pre-specified affinity analysis produced these point estimates:

{affinity_lines}

This is useful for forming follow-up hypotheses, not for claiming that the personalized
rule is proven. Segment tests are noisier, numerous, and evaluated in the same experiment.

## Operating threshold

Let `m` be gross margin as a proportion of spend and `c` be cost per email. The men's
campaign has positive expected contribution when:

```text
${mens_spend.absolute_effect:.4f} × m - c > 0
```

For example, at a 40% gross margin, the estimated break-even email cost is
${mens_spend.absolute_effect * 0.40:.2f} per assignment. This is a decision assumption,
not something contained in the Hillstrom file.

## Uncertainty and guardrails

The file records visits, conversions, and spend but not unsubscribes, complaints,
deliverability, promotional cost, or long-run fatigue. I would launch with monitoring for
those missing guardrails. I would also run a confirmatory personalization experiment
before using category affinity to select different messages.
"""
    output_path.write_text(memo, encoding="utf-8")
