# 8 · Launch & review

← [Prototype](07-prototype.md) · Back to [overview](../README.md)

## Rollout plan

| Phase | Weeks | Who | Exit criteria |
|---|---|---|---|
| **0. Shadow mode** | 1–3 | Checks run silently on all submissions; nothing shown | Each check's precision measured against real review outcomes; any check < 80% (except "worth checking") is fixed or cut |
| **1. A/B test** | 4–10 | First-time developers in launch markets, 50/50 | Decision rules in [Experiment](06-experiment.md) |
| **2. Ramp** | 11–14 | All first-time developers: 25% → 50% → 100% | Guardrails flat at each step |
| **3. Expand** | Next quarter | Returning developers and app updates; v1.1 checks | Each new check passes shadow mode first |

## Launch checklist

- [ ] Every check's copy signed off by policy and legal
- [ ] Shadow-mode precision report reviewed with review operations
- [ ] "Passing is not approval" message live in the panel
- [ ] Dismissal reasons visible to reviewers
- [ ] Dashboards: primary metric, guardrails, precision per check
- [ ] Kill switch per check, tested
- [ ] Help-centre article for each check; support macro for "why am I seeing this?"

## Stakeholder communication

| Audience | What they need | When |
|---|---|---|
| Store leadership | Goal, test design, review-hours impact | Before launch; at test read-out |
| Policy team | Every check's logic and copy; how to add new checks | Sign-off before shadow mode |
| Review operations | What developers see; how dismissals appear in the queue | Week before A/B test |
| Developer support | Copy and help articles for each finding | Week before A/B test |
| Developer community | Blog post and release note once ramped | At 100% |

## Mock post-launch review

> ⚠️ **Illustrative.** This section shows the *format* and *thinking* of a post-launch review. The numbers are a plausible scenario, not results.

**Headline:** first-submission rejection for first-time developers fell **13%** relative to control (45.8% → 39.8%); guardrails flat. **Decision: ship to all first-time developers.**

| Check | Fix rate (assumed → measured) | Takeaway |
|---|---|---|
| PP01 / PP02 blocking gates | 90% → **96%** | Developers fix what blocks them. Keep these as blockers |
| PP07 Ads label | 65% → **81%** | Easiest fix; one click. Model for other checks |
| PP05 Account deletion | 65% → **38%** | Needs a code change, not a form change. Add a sample deletion page template |
| PP08 Data safety | 65% → **44%** | Most dismissed check. Top v1.1 item: pre-fill the form from SDKs (idea B) |

**What surprised us:** only 52% of treated developers scrolled to the panel. Moving the verdict *into* the Submit button ("Submit anyway: 2 likely issues") is the cheapest win for reach.

**What we'd do differently:** run shadow mode longer. Two weeks wasn't enough to measure PP06 precision, because apps aimed at children are rare.

## Roadmap

| Now (v1) | Next (v1.1) | Later (v2) |
|---|---|---|
| 8 checks, Preflight panel, dismissals | Pre-filled data-safety form from SDK list | Same checks on app updates, before policy deadlines |
| Rejection email names the field and fix (idea C) | Live link checks for privacy policy and deletion (PP09) | Rank findings by each developer's history and app type |
| Precision report per check | Verdict inside the Submit button | Explore assisted review for listing issues, with human final say |

---

← [Back to overview](../README.md)
