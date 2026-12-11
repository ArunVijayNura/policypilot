"""PolicyPilot prototype: a pre-submission policy check inside an app store's developer console.

    streamlit run app/app.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pandas as pd  # noqa: E402
import plotly.express as px  # noqa: E402
import streamlit as st  # noqa: E402

from policypilot.data import CATEGORIES, ISSUE_LABEL, RESTRICTED_PERMISSIONS, SDK_CERTIFICATION, generate_submissions  # noqa: E402
from policypilot.experiment import sample_size_per_arm, weeks_to_run  # noqa: E402
from policypilot.impact import (  # noqa: E402
    FIX_RATE,
    REVIEW_MINUTES_PER_CYCLE,
    check_quality,
    outcomes_by_developer,
    preventable_share,
    publish_rate_after_first_review,
    rejection_reasons,
    simulate,
)
from policypilot.rules import BLOCKS, LIKELY, readiness, run_checks  # noqa: E402

DEV_LABEL = {"first_time": "First-time developer", "returning_indie": "Returning indie developer", "studio": "Studio"}
CAT_LABEL = {c: c.capitalize() for c in CATEGORIES} | {"health_fitness": "Health & fitness"}
PERM_LABEL = {"none": "None", "background_location": "Background location", "all_files_access": "All-files access",
              "sms_call_log": "SMS / call log"}
CERT_LABEL = {"certified": "On the certified list", "not_certified": "Not certified", "unknown": "Version not recognised"}
BOX = {BLOCKS: st.error, LIKELY: st.warning}

st.set_page_config(page_title="PolicyPilot · Pre-submission policy check", page_icon="🛫", layout="wide")


@st.cache_data(show_spinner="Generating synthetic submissions…")
def load() -> pd.DataFrame:
    return generate_submissions()


df = load()
first = df[df["developer_type"] == "first_time"]

st.sidebar.header("About")
st.sidebar.write("A prototype from a PM case study: check an app for common policy problems **before** the developer "
                 "submits it, explain each one in plain language, and say exactly how to fix it.")
st.sidebar.caption("All data is synthetic. Not affiliated with any app store.")
st.sidebar.divider()
st.sidebar.markdown("[📄 Read the PM case study](https://github.com/ArunVijayNura/policypilot#readme)")

st.title("🛫 PolicyPilot · Pre-submission policy check")
st.caption("Prototype from a PM case study · synthetic data · find the problems a reviewer would find, before you submit")

pv = publish_rate_after_first_review(df)
studio_rej = df.loc[df["developer_type"] == "studio", "rejected"].mean()
gap = (first["rejected"].mean() - studio_rej) * 100
k1, k2, k3, k4 = st.columns(4)
k1.metric("First submissions (sample)", f"{len(df):,}")
k2.metric("First-timers rejected", f"{first['rejected'].mean():.0%}", f"{gap:+.0f} pts vs studios",
          delta_color="inverse", help="Share of first-time developers whose first submission was rejected.")
k3.metric("Preventable rejections", f"{preventable_share(first):.0%}",
          help="First-time developers' rejections where an automated check fired for every issue the reviewer found.")
k4.metric("Publish after a rejection", f"{pv['rejected']:.0%}", f"{(pv['rejected'] - pv['approved']) * 100:+.0f} pts vs approved",
          help="First-time developers who publish within 60 days after their first submission was rejected.")

t_check, t_why, t_quality, t_exp = st.tabs(["🛫 Preflight check", "📊 Why apps get rejected", "🎯 Check quality & impact",
                                            "🧪 Experiment planner"])

with t_check:
    st.write("This is what a developer sees before pressing **Submit for review**. Pick a sample app, then change its "
             "settings to fix the findings and watch the verdict change.")
    n_found = first.apply(lambda r: len(run_checks(r)), axis=1)
    samples = first.assign(n=n_found).sort_values(["n", "submission_id"], ascending=[False, True]).head(60)["submission_id"].tolist()
    sid = st.selectbox("Sample app", samples, format_func=lambda s: f"{s} · {CAT_LABEL[df.set_index('submission_id').loc[s, 'category']]}")
    row = df.set_index("submission_id").loc[sid]
    k = f"_{sid}"
    left, right = st.columns([2, 3])
    with left:
        st.subheader("What's in the app")
        sub = {
            "category": st.selectbox("Category", CATEGORIES, CATEGORIES.index(row["category"]), format_func=CAT_LABEL.get, key="c" + k),
            "has_ads_sdk": st.checkbox("Includes an ads SDK", row["has_ads_sdk"], key="a" + k),
            "has_analytics_sdk": st.checkbox("Includes an analytics SDK", row["has_analytics_sdk"], key="an" + k),
            "has_account_creation": st.checkbox("Users can create an account", row["has_account_creation"], key="ac" + k),
            "audience_includes_kids": st.checkbox("Target audience includes children", row["audience_includes_kids"], key="kid" + k),
            "restricted_permission": st.selectbox("Sensitive permission requested", RESTRICTED_PERMISSIONS,
                                                  RESTRICTED_PERMISSIONS.index(row["restricted_permission"]),
                                                  format_func=PERM_LABEL.get, key="p" + k),
            "sdk_certification": st.selectbox("Ads SDK status for children's apps", SDK_CERTIFICATION,
                                              SDK_CERTIFICATION.index(row["sdk_certification"]), format_func=CERT_LABEL.get,
                                              key="sc" + k),
        }
        st.subheader("What the developer declared")
        sub |= {
            "target_api_ok": st.checkbox("Targets the minimum API level or higher", row["target_api_ok"], key="t" + k),
            "content_rating_done": st.checkbox("Content rating questionnaire done", row["content_rating_done"], key="cr" + k),
            "privacy_policy": st.checkbox("Privacy policy link added", row["privacy_policy"], key="pp" + k),
            "ds_declares_collection": st.checkbox("Data-safety form says data is collected", row["ds_declares_collection"], key="ds" + k),
            "contains_ads_declared": st.checkbox("'Contains ads' set to Yes", row["contains_ads_declared"], key="ca" + k),
            "permission_declared": st.checkbox("Permission declaration filled in", row["permission_declared"], key="pd" + k),
            "account_deletion_declared": st.checkbox("Account deletion option and link provided", row["account_deletion_declared"],
                                                     key="ad" + k),
        }
    with right:
        findings = run_checks(sub)
        verdict = readiness(findings)
        st.subheader("Preflight result")
        (st.success if verdict.startswith("Ready") else st.error if verdict.startswith("Not") else st.warning)(f"**{verdict}**")
        n_block = sum(f.severity == BLOCKS for f in findings)
        n_likely = sum(f.severity == LIKELY for f in findings)
        m1, m2, m3 = st.columns(3)
        m1.metric("Will block", n_block)
        m2.metric("Likely rejection", n_likely)
        m3.metric("Worth checking", len(findings) - n_block - n_likely)
        for f in findings:
            BOX.get(f.severity, st.info)(f"**{f.id} · {f.title}**  \n_{f.severity}_  \n\n**Why:** {f.why}  \n\n**How to fix:** {f.fix}")
        if not findings:
            st.write("No issues found by the automated checks. A reviewer still checks the store listing and how the app works.")
        if row["rejected"]:
            caught = [ISSUE_LABEL[c.removeprefix("caught_")].lower() for c in df.columns if c.startswith("caught_") and row[c]]
            st.caption(f"In the synthetic history, this submission was rejected for: {'; '.join(caught)}.")

with t_why:
    r = rejection_reasons(first).assign(Type=lambda d: d["detectable"].map({True: "A check can see this", False: "Needs a human reviewer"}))
    r = r.sort_values("share_of_rejections")
    fig = px.bar(r, x="share_of_rejections", y="label", color="Type", orientation="h",
                 color_discrete_map={"A check can see this": "#1f6feb", "Needs a human reviewer": "#9aa4b2"},
                 labels={"share_of_rejections": "Share of rejections it appears in", "label": ""},
                 title="Why first-time developers' first submissions get rejected")
    fig.update_layout(xaxis_tickformat=".0%", height=460, legend_title_text="")
    st.plotly_chart(fig, width="stretch")
    st.caption("A rejection can have more than one reason, so shares add up to more than 100%.")
    out = outcomes_by_developer(df)
    out.index = out.index.map(DEV_LABEL).rename("Developer")
    out = out.rename(columns={"submissions": "Submissions", "rejected_first_time": "Rejected first time",
                              "published_60d": "Published within 60 days", "median_days_to_publish": "Median days to publish"})
    st.dataframe(out.style.format({"Rejected first time": "{:.0%}", "Published within 60 days": "{:.0%}",
                                   "Median days to publish": "{:.1f}"}), width="stretch")
    st.info(f"**Key insight:** most rejections are **form and setup mistakes, not bad apps**. For first-time developers, "
            f"{preventable_share(first):.0%} of rejections came only from issues an automated check can see. And a first "
            f"rejection is costly: only {pv['rejected']:.0%} of those first-timers publish within 60 days, vs {pv['approved']:.0%} "
            "of those approved first time.")

with t_quality:
    st.write("Every check is measured against what reviewers actually found. A check that cries wolf trains developers "
             "to ignore all of them, so precision matters as much as coverage.")
    q = check_quality(df)
    for col in ("fires_on", "precision", "recall", "rejected_when_fired"):
        q[col] = (q[col] * 100).round(0)
    st.dataframe(
        q.drop(columns="severity"), hide_index=True, width="stretch",
        column_config={
            "check": "Check", "title": st.column_config.TextColumn("What it looks for", width="large"),
            "fires_on": st.column_config.NumberColumn("Fires on", format="%d%%"),
            "precision": st.column_config.NumberColumn("Real issue when fired", format="%d%%"),
            "recall": st.column_config.NumberColumn("Real issues found", format="%d%%"),
            "rejected_when_fired": st.column_config.NumberColumn("Rejected when fired", format="%d%%"),
        },
    )
    st.subheader("What if first-time developers act on the findings?")
    c1, c2 = st.columns(2)
    fb = c1.slider("Blocking findings fixed", 0.0, 1.0, FIX_RATE["blocking"], 0.05, format="%.2f")
    fo = c2.slider("Other findings fixed", 0.0, 1.0, FIX_RATE["other"], 0.05, format="%.2f")
    s = simulate(first, fb, fo)
    m1, m2, m3 = st.columns(3)
    change = (s["rejection_after"] - s["rejection_before"]) * 100
    m1.metric("First-submission rejection", f"{s['rejection_after']:.0%}", f"{change:+.0f} pts",
              delta_color="inverse")
    m2.metric(f"Rejections avoided (of {len(first):,})", f"{s['rejections_avoided']:,}")
    m3.metric("Reviewer hours saved*", f"{s['review_hours_saved']:,.0f}")
    st.caption(f"*Assumes {REVIEW_MINUTES_PER_CYCLE} reviewer minutes per extra review cycle. Fix rates are planning "
               "assumptions; the A/B test replaces them. This assumes every developer sees the findings.")

with t_exp:
    st.write("Size the A/B test before building. A test that needs a year of traffic is a roadmap problem, not a stats problem.")
    c1, c2, c3 = st.columns(3)
    base = c1.number_input("Baseline first-submission rejection", 0.01, 0.9, round(float(first["rejected"].mean()), 2), 0.01,
                           format="%.2f")
    lift = c2.slider("Relative reduction to detect", 0.05, 0.5, 0.10, 0.05)
    weekly = c3.number_input("First-time developers submitting / week", 50, 50000, 600, 50)
    n = sample_size_per_arm(base, lift)
    w = weeks_to_run(n, weekly)
    m1, m2, m3 = st.columns(3)
    m1.metric("Treatment rejection rate", f"{base * (1 - lift):.1%}")
    m2.metric("Developers per arm", f"{n:,}")
    m3.metric("Weeks to run", w)
    grid = pd.DataFrame([{"Reduction to detect": f"{x:.0%}", "Developers per arm": f"{sample_size_per_arm(base, x):,}",
                          "Weeks to run": weeks_to_run(sample_size_per_arm(base, x), weekly)} for x in (0.10, 0.15, 0.20, 0.25, 0.30)])
    st.dataframe(grid, hide_index=True, width="stretch")
