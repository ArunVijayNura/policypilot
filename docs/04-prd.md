# 4 · PRD: PolicyPilot v1

← [Prioritisation](03-prioritisation.md) · Next: [Metrics →](05-metrics.md)

| | |
|---|---|
| **Status** | Ready for build |
| **Owner** | Product Manager, Developer Policy Experience |
| **Partners** | Policy, App review operations, Developer support, Console engineering, Data science, Legal/Privacy |
| **Target launch** | 2 quarters: build in Q1, A/B test in Q2 |

## 1. Summary

PolicyPilot runs a set of checks on a new app at the moment the developer is about to submit it. It finds the problems a reviewer would most likely reject the app for, explains each in plain language, and says exactly which field to change.

## 2. Goals and non-goals

**Goals**
- Cut first-submission rejections for first-time developers by **15%** (46% → ~39%)
- Raise first-timers' 60-day publish rate from **79%** to **82%**
- Keep every shipped check at **≥ 80%** "real issue when fired" (precision), except checks labelled "worth checking"

**Non-goals**
- Changing policy or review strictness
- Judging store-listing content or app behaviour
- Replacing human review for any app

## 3. Users and user stories

| As a… | I want to… | So that… |
|---|---|---|
| First-time developer | see what would get my app rejected before I submit | I don't lose a week to a rejection |
| First-time developer | be told which field to change and how | I fix the right thing the first time |
| Returning developer | be warned when a rule has changed since my last app | old habits don't get me rejected |
| Developer | dismiss a warning that doesn't apply, with a reason | I'm not blocked by a false alarm |
| Reviewer | see which warnings the developer dismissed and why | I can focus my review there |
| Policy team | add or tune a check without a console release | checks keep up with policy changes |

## 4. Requirements

### Checks (v1)
| ID | Check | Shown as | Priority |
|---|---|---|---|
| PP01 | Target API level below the minimum | Will block submission | P0 |
| PP02 | Content rating questionnaire not done | Will block submission | P0 |
| PP03 | Sensitive permission without a declaration | Likely rejection | P0 |
| PP04 | Privacy policy link missing | Likely rejection | P0 |
| PP05 | Account creation without account deletion | Likely rejection | P0 |
| PP06 | Ads SDK not certified for apps aimed at children | Likely rejection | P0 |
| PP07 | Ads SDK found, but "contains ads" says no | Likely rejection | P0 |
| PP08 | Data-safety form may not match the SDKs | Worth checking | P0 |
| PP09 | Privacy-policy and deletion links return an error | Likely rejection | P1 (v1.1) |

### Experience
| ID | Requirement | Priority |
|---|---|---|
| E1 | Checks run automatically when the developer opens *Submit for review*, and on demand from the dashboard | P0 |
| E2 | Each finding shows: title, why it matters, how to fix, a deep link to the exact form field | P0 |
| E3 | Findings ordered: blocking, likely rejection, worth checking | P0 |
| E4 | Non-blocking findings can be dismissed with a reason; the reviewer sees dismissals | P0 |
| E5 | Re-run is instant after a fix, so the developer sees the item turn green | P1 |

### Platform
| ID | Requirement | Priority |
|---|---|---|
| X1 | Checks defined as config (condition, copy, severity), owned by the policy team | P1 |
| X2 | Log every check firing, fix and dismissal; join to review outcome for a weekly precision report | P0 |
| X3 | Kill switch per check | P0 |

## 5. User experience

- A single **"Preflight" panel** above the Submit button, never a pop-up.
- The verdict comes first: *Ready to submit* / *Risky* / *Not ready*, then the findings.
- Copy never says "you violated". It says what to change: *"Set 'Contains ads' to Yes, or remove the ads SDK."*

The [working prototype](07-prototype.md) shows this panel.

## 6. Edge cases

| Case | Behaviour |
|---|---|
| SDK set up so it doesn't collect data | PP08 is "worth checking" and can be dismissed with that reason |
| SDK version not in the certified catalogue | PP06 says "may not be approved" and links to the catalogue; doesn't block |
| Policy changes mid-submission | Checks use the rules in force on the submission date |
| Developer dismisses every warning | Submission proceeds; reviewer sees the dismissals |
| Updates to apps already live | Out of scope for v1; same checks run on updates in v1.1 |

## 7. Privacy and policy

- Uses only what the developer has already uploaded or entered; nothing new is collected.
- Passing PolicyPilot is **not** approval. The panel says so, to avoid a false promise.
- Policy and legal sign off on every check's copy.

## 8. Dependencies and risks

| Risk | Mitigation |
|---|---|
| Developers treat "no findings" as a guarantee | Clear copy; reviewer still checks everything |
| Bad actors use the checks to learn how to slip through | Checks cover form consistency only, not abuse signals; abuse detection stays server-side |
| False positives annoy developers | Precision report per check; auto-alert below 80%; dismiss with reason |
| Checks go stale as policy changes | Config-driven checks owned by policy team; quarterly review |

## 9. Launch plan

See [Launch & review →](08-launch-and-review.md).
