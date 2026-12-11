"""Turning submission history into product decisions: why apps get rejected,
how good each check is, and what pre-submission checks could change."""

from __future__ import annotations

import numpy as np
import pandas as pd

from .data import DETECTABLE_ISSUES, ISSUE_LABEL, ISSUES
from .rules import BLOCKS, CHECKS, flag_matrix

CHECK_FOR_ISSUE = {c.issue: c.id for c in CHECKS}

# Planning assumptions, to be replaced by the A/B test (docs/06-experiment.md).
FIX_RATE = {"blocking": 0.90, "other": 0.65}
REVIEW_MINUTES_PER_CYCLE = 25


def rejection_reasons(df: pd.DataFrame) -> pd.DataFrame:
    """For each issue: share of rejected submissions where review caught it, and whether a check can see it."""
    rej = df[df["rejected"]]
    rows = [
        {
            "issue": i,
            "label": ISSUE_LABEL[i],
            "share_of_rejections": float(rej[f"caught_{i}"].mean()) if len(rej) else 0.0,
            "detectable": i in DETECTABLE_ISSUES,
        }
        for i in ISSUES
    ]
    return pd.DataFrame(rows).sort_values("share_of_rejections", ascending=False).reset_index(drop=True)


def preventable_share(df: pd.DataFrame) -> float:
    """Share of rejections where a check fired for every issue review caught.

    These are the rejections a developer could have avoided before submitting, if they acted on the findings.
    """
    rej = df[df["rejected"]]
    if rej.empty:
        return 0.0
    flags = flag_matrix(rej)
    missed = pd.Series(False, index=rej.index)
    for i in ISSUES:
        caught = rej[f"caught_{i}"]
        missed |= caught & ~flags[CHECK_FOR_ISSUE[i]] if i in CHECK_FOR_ISSUE else caught
    return float((~missed).mean())


def outcomes_by_developer(df: pd.DataFrame) -> pd.DataFrame:
    """First-submission rejection rate, publish rate and time to publish for each developer type."""
    g = df.groupby("developer_type")
    out = pd.DataFrame({
        "submissions": g.size(),
        "rejected_first_time": g["rejected"].mean(),
        "published_60d": g["published_60d"].mean(),
        "median_days_to_publish": g["days_to_publish"].median(),
    })
    return out.reindex(["first_time", "returning_indie", "studio"])


def publish_rate_after_first_review(df: pd.DataFrame, developer_type: str = "first_time") -> pd.Series:
    """Publish-within-60-days rate split by whether the first submission was rejected."""
    d = df[df["developer_type"] == developer_type]
    return d.groupby("rejected")["published_60d"].mean().rename({False: "approved", True: "rejected"})


def check_quality(df: pd.DataFrame) -> pd.DataFrame:
    """Precision and recall of each check against the real issue it targets."""
    flags = flag_matrix(df)
    rows = []
    for c in CHECKS:
        fired = flags[c.id]
        real = df[f"issue_{c.issue}"]
        rows.append({
            "check": c.id,
            "title": c.title,
            "severity": c.severity,
            "fires_on": float(fired.mean()),
            "precision": float(real[fired].mean()) if fired.any() else float("nan"),
            "recall": float(fired[real].mean()) if real.any() else float("nan"),
            "rejected_when_fired": float(df.loc[fired, f"caught_{c.issue}"].mean()) if fired.any() else float("nan"),
        })
    return pd.DataFrame(rows)


def simulate(df: pd.DataFrame, fix_blocking: float = FIX_RATE["blocking"], fix_other: float = FIX_RATE["other"],
             seed: int = 0) -> dict:
    """What-if: every submission runs the checks and the developer fixes each finding with the given chance.

    A fixed finding removes the real issue it points to (if there was one). Issues no check can see
    stay, so they still cause rejections. Review catch draws are reused, so the comparison is like-for-like.
    """
    rng = np.random.default_rng(seed)
    flags = flag_matrix(df)
    caught_after = df[[f"caught_{i}" for i in ISSUES]].copy()
    for c in CHECKS:
        p = fix_blocking if c.severity == BLOCKS else fix_other
        fixed = flags[c.id].to_numpy() & (rng.random(len(df)) < p)
        caught_after[f"caught_{c.issue}"] = caught_after[f"caught_{c.issue}"].to_numpy() & ~fixed
    rejected_after = caught_after.any(axis=1)
    before, after = float(df["rejected"].mean()), float(rejected_after.mean())
    avoided = int(df["rejected"].sum() - rejected_after.sum())
    mean_extra_cycles = float((df.loc[df["rejected"], "review_cycles"] - 1).mean()) if df["rejected"].any() else 0.0
    return {
        "rejection_before": before,
        "rejection_after": after,
        "relative_reduction": (before - after) / before if before else 0.0,
        "rejections_avoided": avoided,
        "review_hours_saved": avoided * mean_extra_cycles * REVIEW_MINUTES_PER_CYCLE / 60,
        "rejected_after": rejected_after,
    }
