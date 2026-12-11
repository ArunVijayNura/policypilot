import pytest

from policypilot.data import DETECTABLE_ISSUES, ISSUE_LABEL, ISSUES, generate_submissions
from policypilot.experiment import sample_size_per_arm, weeks_to_run
from policypilot.impact import (
    check_quality,
    outcomes_by_developer,
    preventable_share,
    publish_rate_after_first_review,
    rejection_reasons,
    simulate,
)
from policypilot.rules import BLOCKS, CHECKS, flag_matrix, readiness, run_checks


@pytest.fixture(scope="module")
def data():
    return generate_submissions(n=4000, seed=3)


CLEAN = {
    "category": "tools", "has_ads_sdk": True, "has_analytics_sdk": True, "has_account_creation": True,
    "audience_includes_kids": False, "restricted_permission": "none", "sdk_certification": "certified",
    "ds_declares_collection": True, "contains_ads_declared": True, "privacy_policy": True,
    "permission_declared": False, "account_deletion_declared": True, "target_api_ok": True, "content_rating_done": True,
}


def test_generator_is_deterministic(data):
    assert data.equals(generate_submissions(n=4000, seed=3))


def test_rejection_needs_a_caught_issue(data):
    caught = data[[f"caught_{i}" for i in ISSUES]].any(axis=1)
    assert (data["rejected"] == caught).all()
    # review can only catch an issue that is really there
    for i in ISSUES:
        assert not (data[f"caught_{i}"] & ~data[f"issue_{i}"]).any()


def test_first_time_developers_struggle_most(data):
    out = outcomes_by_developer(data)
    assert out.loc["first_time", "rejected_first_time"] > out.loc["studio", "rejected_first_time"]
    rates = publish_rate_after_first_review(data)
    assert rates["approved"] > rates["rejected"] + 0.2


def test_clean_submission_passes_and_each_mistake_is_explained():
    assert run_checks(CLEAN) == []
    assert readiness([]) == "Ready to submit"
    broken = {**CLEAN, "target_api_ok": False, "contains_ads_declared": False}
    found = run_checks(broken)
    assert [c.id for c in found] == ["PP01", "PP07"]  # blocking item first
    assert found[0].severity == BLOCKS and readiness(found).startswith("Not ready")
    assert all(c.why and c.fix for c in CHECKS)


def test_checks_work_the_same_on_one_row_and_a_table(data):
    flags = flag_matrix(data)
    for idx in data.sample(200, random_state=1).index:
        row = data.loc[idx].to_dict()
        assert {c.id for c in run_checks(row)} == set(flags.columns[flags.loc[idx]])


def test_every_detectable_issue_has_a_check_and_a_label():
    assert {c.issue for c in CHECKS} == set(DETECTABLE_ISSUES)
    assert set(ISSUE_LABEL) == set(ISSUES)


def test_checks_are_precise_but_not_magic(data):
    q = check_quality(data).set_index("check")
    assert (q["precision"] > 0.6).all()
    assert q.loc["PP01", "precision"] == 1.0  # deterministic gate
    assert q["recall"].min() < 1.0  # some real issues are invisible to form checks


def test_rejection_reasons_and_preventable_share(data):
    r = rejection_reasons(data)
    assert r["share_of_rejections"].is_monotonic_decreasing
    assert 0.3 < preventable_share(data) < 0.95


def test_fixing_findings_cuts_rejections_but_not_to_zero(data):
    s = simulate(data)
    assert 0 < s["rejection_after"] < s["rejection_before"]
    assert s["rejections_avoided"] > 0
    none = simulate(data, fix_blocking=0, fix_other=0)
    assert none["rejection_after"] == pytest.approx(none["rejection_before"])


def test_sample_size_matches_known_value():
    # 20% -> 17% at alpha 0.05, power 0.8 needs ~2,630 per arm (standard two-proportion formula).
    assert 2600 < sample_size_per_arm(0.20, 0.15) < 2660
    assert sample_size_per_arm(0.4, 0.10) > sample_size_per_arm(0.4, 0.20)


def test_experiment_inputs_are_validated():
    with pytest.raises(ValueError):
        sample_size_per_arm(1.5, 0.1)
    with pytest.raises(ValueError):
        weeks_to_run(100, 0)
    assert weeks_to_run(1000, 500) == 4
