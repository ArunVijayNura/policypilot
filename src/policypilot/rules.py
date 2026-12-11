"""The pre-submission checks.

Each check looks only at what the developer has uploaded or filled in (manifest,
SDK list, console forms). It never sees the "real" issue columns, so its
precision can be measured honestly against them.

The same condition runs on one submission (a dict, in the developer view) or on
a whole DataFrame (to measure check quality).
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass

import numpy as np
import pandas as pd

BLOCKS = "Will block submission"
LIKELY = "Likely rejection"
CHECK = "Worth checking"
SEVERITY_ORDER = {BLOCKS: 0, LIKELY: 1, CHECK: 2}


def _not(x):
    return np.logical_not(x)


@dataclass(frozen=True)
class Check:
    id: str
    issue: str  # the issue this check is trying to catch (see data.DETECTABLE_ISSUES)
    title: str
    severity: str
    why: str
    fix: str
    condition: Callable[[Mapping], object]


CHECKS: list[Check] = [
    Check(
        "PP01", "target_api_too_low", "Target API level is below the store minimum", BLOCKS,
        "New apps must target a recent API level. The console rejects older targets automatically.",
        "Raise targetSdkVersion in your build file, test on a current device, then upload a new build.",
        lambda s: _not(s["target_api_ok"]),
    ),
    Check(
        "PP02", "content_rating_missing", "Content rating questionnaire is not done", BLOCKS,
        "Every app needs a content rating before it can be published.",
        "Open 'Content rating', answer the questionnaire (about 5 minutes) and save.",
        lambda s: _not(s["content_rating_done"]),
    ),
    Check(
        "PP03", "undeclared_sensitive_permission", "Sensitive permission without a declaration", LIKELY,
        "Permissions like SMS, call log, background location or all-files access need a declaration "
        "that explains why your app's core feature needs them.",
        "Remove the permission if a core feature doesn't need it. Otherwise fill in the permission "
        "declaration and add a short video of the feature.",
        lambda s: (s["restricted_permission"] != "none") & _not(s["permission_declared"]),
    ),
    Check(
        "PP04", "missing_privacy_policy", "Privacy policy link is missing", LIKELY,
        "Apps that handle personal data, have accounts or ad/analytics SDKs, or are aimed at children "
        "need a working privacy policy link.",
        "Publish a privacy policy page on a public URL (not a PDF) and add the link in 'App content'.",
        lambda s: _not(s["privacy_policy"])
        & (
            s["has_account_creation"]
            | s["has_ads_sdk"]
            | s["has_analytics_sdk"]
            | s["audience_includes_kids"]
            | np.isin(s["category"], ["finance", "health_fitness"])
        ),
    ),
    Check(
        "PP05", "no_account_deletion", "Users can create an account but can't delete it", LIKELY,
        "If people can sign up in your app, they must be able to ask for their account and data to be deleted.",
        "Add a 'Delete account' option in the app and a web link for people who already uninstalled, "
        "then add that link in the data-safety form.",
        lambda s: s["has_account_creation"] & _not(s["account_deletion_declared"]),
    ),
    Check(
        "PP06", "kids_ads_sdk", "Ads SDK may not be approved for apps aimed at children", LIKELY,
        "Apps whose audience includes children may only use ad SDKs that are certified for families.",
        "Check your ad SDK version against the certified list. Update it, or remove children from the target audience.",
        lambda s: s["audience_includes_kids"] & s["has_ads_sdk"] & (s["sdk_certification"] != "certified"),
    ),
    Check(
        "PP07", "ads_declaration_mismatch", "Ads SDK found, but you said the app has no ads", LIKELY,
        "The store shows a 'Contains ads' label. It must match what the app actually does.",
        "Set 'Contains ads' to Yes, or remove the ads SDK if you don't show ads.",
        lambda s: s["has_ads_sdk"] & _not(s["contains_ads_declared"]),
    ),
    Check(
        "PP08", "data_safety_mismatch", "Data-safety form may not match your SDKs", CHECK,
        "Your app includes ad or analytics SDKs, which usually collect data such as device IDs, "
        "but your data-safety form says no data is collected.",
        "Check each SDK's data-disclosure guide. If it collects data, update the form. If you turned "
        "collection off, you can ignore this.",
        lambda s: (s["has_ads_sdk"] | s["has_analytics_sdk"]) & _not(s["ds_declares_collection"]),
    ),
]

CHECK_BY_ID = {c.id: c for c in CHECKS}


def run_checks(submission: Mapping) -> list[Check]:
    """Checks that fire for one submission, most serious first."""
    fired = [c for c in CHECKS if bool(c.condition(submission))]
    return sorted(fired, key=lambda c: (SEVERITY_ORDER[c.severity], c.id))


def readiness(findings: list[Check]) -> str:
    """One-line verdict a developer sees above the findings."""
    if any(f.severity == BLOCKS for f in findings):
        return "Not ready: fix the blocking items first"
    if any(f.severity == LIKELY for f in findings):
        return "Risky: likely to be rejected as it stands"
    if findings:
        return "Ready, with items worth checking"
    return "Ready to submit"


def flag_matrix(df: pd.DataFrame) -> pd.DataFrame:
    """One boolean column per check: did it fire for each submission?"""
    return pd.DataFrame({c.id: np.asarray(c.condition(df), dtype=bool) for c in CHECKS}, index=df.index)
