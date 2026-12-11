"""Synthetic app submissions for an app store's developer console.

Everything here is generated. The rates below are illustrative assumptions,
written down so anyone can question them:

* First-time developers make setup and declaration mistakes far more often
  than returning developers and studios (``MISTAKE_RATE``).
* Some issues are visible in the submission itself (manifest, SDK list, forms),
  so a pre-submission check can spot them. Others, like a misleading store
  listing, need a human reviewer.
* A reviewer does not catch every real issue (``CATCH_RATE``); one caught issue
  is enough for a rejection.
* A first rejection makes first-time developers much more likely to give up.

See docs/01-problem.md for how these assumptions shape the case study.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

DEV_TYPES = ["first_time", "returning_indie", "studio"]
CATEGORIES = ["games", "tools", "education", "health_fitness", "finance", "social", "shopping"]
RESTRICTED_PERMISSIONS = ["none", "background_location", "all_files_access", "sms_call_log"]
SDK_CERTIFICATION = ["certified", "not_certified", "unknown"]

# How likely each developer type is to make a given mistake, relative to a first-timer.
MISTAKE_RATE = {"first_time": 1.0, "returning_indie": 0.45, "studio": 0.22}

# Issues a check can see in the submission, and issues only a human reviewer can judge.
DETECTABLE_ISSUES = [
    "target_api_too_low",
    "content_rating_missing",
    "missing_privacy_policy",
    "undeclared_sensitive_permission",
    "no_account_deletion",
    "ads_declaration_mismatch",
    "kids_ads_sdk",
    "data_safety_mismatch",
]
HUMAN_ONLY_ISSUES = ["misleading_listing", "minimum_functionality", "impersonation"]
ISSUES = DETECTABLE_ISSUES + HUMAN_ONLY_ISSUES

# Chance that review catches an issue when it is really there (assumption).
CATCH_RATE = {
    "target_api_too_low": 1.0,  # automated gate
    "content_rating_missing": 1.0,  # automated gate
    "missing_privacy_policy": 0.95,
    "undeclared_sensitive_permission": 0.92,
    "no_account_deletion": 0.80,
    "ads_declaration_mismatch": 0.65,
    "kids_ads_sdk": 0.85,
    "data_safety_mismatch": 0.70,
    "misleading_listing": 0.60,
    "minimum_functionality": 0.70,
    "impersonation": 0.85,
}

ISSUE_LABEL = {
    "target_api_too_low": "Target API level below the minimum",
    "content_rating_missing": "Content rating questionnaire not done",
    "missing_privacy_policy": "Missing or broken privacy policy link",
    "undeclared_sensitive_permission": "Sensitive permission without a declaration",
    "no_account_deletion": "No way to delete an account",
    "ads_declaration_mismatch": "Ads SDK found, but 'contains ads' says no",
    "kids_ads_sdk": "Ads SDK not approved for apps aimed at children",
    "data_safety_mismatch": "Data-safety form doesn't match the SDKs",
    "misleading_listing": "Misleading store listing",
    "minimum_functionality": "App doesn't work or does too little",
    "impersonation": "Impersonation or IP problem",
}


def generate_submissions(n: int = 6000, seed: int = 11) -> pd.DataFrame:
    """Return one row per first submission of a new app, with what it contains, what was declared,
    the real issues it has, the review outcome, and whether the app was published within 60 days."""
    rng = np.random.default_rng(seed)
    dev = rng.choice(DEV_TYPES, n, p=[0.40, 0.38, 0.22])
    cat = rng.choice(CATEGORIES, n, p=[0.27, 0.20, 0.13, 0.11, 0.08, 0.10, 0.11])
    m = pd.Series(dev).map(MISTAKE_RATE).to_numpy()

    def chance(p) -> np.ndarray:
        return rng.random(n) < p

    def by_cat(mapping: dict, default: float) -> np.ndarray:
        return pd.Series(cat).map(mapping).fillna(default).to_numpy()

    # ---- what is in the app ----
    has_ads_sdk = chance(by_cat({"games": 0.70, "tools": 0.55, "education": 0.40, "finance": 0.12}, 0.35))
    has_analytics_sdk = chance(0.72)
    # Some SDKs are set up so they don't collect user data; a check can't tell from the SDK list.
    sdk_collects_data = (has_ads_sdk | has_analytics_sdk) & chance(0.84)
    has_account_creation = chance(by_cat({"social": 0.92, "shopping": 0.85, "finance": 0.95, "health_fitness": 0.60}, 0.30))
    audience_includes_kids = chance(by_cat({"education": 0.45, "games": 0.30}, 0.04))
    restricted_permission = np.where(
        cat == "finance",
        rng.choice(RESTRICTED_PERMISSIONS, n, p=[0.82, 0.04, 0.04, 0.10]),
        rng.choice(RESTRICTED_PERMISSIONS, n, p=[0.86, 0.07, 0.05, 0.02]),
    )
    sdk_certification = np.where(has_ads_sdk, rng.choice(SDK_CERTIFICATION, n, p=[0.55, 0.20, 0.25]), "certified")
    # "unknown" SDK versions turn out to be approved about half the time.
    sdk_truly_certified = (sdk_certification == "certified") | ((sdk_certification == "unknown") & chance(0.5))

    # ---- what the developer declared ----
    sdk_any = has_ads_sdk | has_analytics_sdk
    ds_declares_collection = np.where(sdk_any | has_account_creation, chance(1 - 0.16 * m), chance(0.10))
    contains_ads_declared = np.where(has_ads_sdk, chance(1 - 0.15 * m), chance(0.02))
    privacy_policy = chance(1 - 0.08 * m)
    permission_declared = (restricted_permission != "none") & chance(1 - 0.30 * m)
    account_deletion_declared = has_account_creation & chance(1 - 0.18 * m)
    target_api_ok = chance(1 - 0.06 * m)
    content_rating_done = chance(1 - 0.04 * m)

    # Declared, but wrong in a way no form check can see: a dead privacy-policy link, a deletion link
    # that 404s, a permission reason that doesn't hold up, a data-safety form that is only partly filled in.
    policy_link_broken = privacy_policy & chance(0.03)
    deletion_link_broken = account_deletion_declared & chance(0.05)
    permission_reason_weak = permission_declared & chance(0.15)
    ds_form_incomplete = sdk_collects_data & ds_declares_collection & chance(0.05 + 0.05 * m)

    collects_personal_data = has_account_creation | sdk_collects_data | np.isin(cat, ["finance", "health_fitness"])

    issues = {
        "target_api_too_low": ~target_api_ok,
        "content_rating_missing": ~content_rating_done,
        "missing_privacy_policy": (collects_personal_data | audience_includes_kids) & (~privacy_policy | policy_link_broken),
        "undeclared_sensitive_permission": (restricted_permission != "none") & (~permission_declared | permission_reason_weak),
        "no_account_deletion": has_account_creation & (~account_deletion_declared | deletion_link_broken),
        "ads_declaration_mismatch": has_ads_sdk & ~contains_ads_declared,
        "kids_ads_sdk": audience_includes_kids & has_ads_sdk & ~sdk_truly_certified,
        "data_safety_mismatch": sdk_collects_data & (~ds_declares_collection | ds_form_incomplete),
        "misleading_listing": chance(0.015 + 0.05 * m),
        "minimum_functionality": chance(0.01 + 0.035 * m),
        "impersonation": chance(0.004 + 0.012 * m),
    }

    df = pd.DataFrame({
        "submission_id": [f"app_{i:05d}" for i in range(n)],
        "developer_type": dev,
        "category": cat,
        "has_ads_sdk": has_ads_sdk,
        "has_analytics_sdk": has_analytics_sdk,
        "has_account_creation": has_account_creation,
        "audience_includes_kids": audience_includes_kids,
        "restricted_permission": restricted_permission,
        "sdk_certification": sdk_certification,
        "ds_declares_collection": ds_declares_collection,
        "contains_ads_declared": contains_ads_declared,
        "privacy_policy": privacy_policy,
        "permission_declared": permission_declared,
        "account_deletion_declared": account_deletion_declared,
        "target_api_ok": target_api_ok,
        "content_rating_done": content_rating_done,
    })
    for name, has in issues.items():
        df[f"issue_{name}"] = has
        df[f"caught_{name}"] = has & chance(CATCH_RATE[name])

    caught = df[[f"caught_{i}" for i in ISSUES]].to_numpy()
    df["rejected"] = caught.any(axis=1)

    # ---- what happens next ----
    extra_cycles = rng.poisson(np.where(dev == "first_time", 0.6, 0.3))
    df["review_cycles"] = np.where(df["rejected"], 2 + extra_cycles, 1)
    review_days = rng.lognormal(np.log(2.2), 0.45, n) * df["review_cycles"]
    fix_days = np.where(df["rejected"], rng.lognormal(np.log(np.where(dev == "first_time", 4.0, 2.0)), 0.6) * (df["review_cycles"] - 1), 0)
    p_publish = np.where(df["rejected"], pd.Series(dev).map({"first_time": 0.58, "returning_indie": 0.82, "studio": 0.94}), 0.97)
    df["published_60d"] = chance(p_publish)
    df["days_to_publish"] = np.where(df["published_60d"], np.round(review_days + fix_days, 1), np.nan)
    return df


def issue_columns(prefix: str = "issue") -> list[str]:
    return [f"{prefix}_{i}" for i in ISSUES]
