# 3 · Prioritisation

← [Discovery](02-discovery.md) · Next: [PRD →](04-prd.md)

## Ideas considered

Ten ideas came out of discovery. Each was scored with **RICE** (Reach × Impact × Confidence ÷ Effort).

- **Reach:** share of first-time developers' submissions affected per quarter
- **Impact:** expected effect on first-submission rejection (3 = big, 2 = medium, 1 = small, 0.5 = minimal)
- **Confidence:** how strong the evidence is
- **Effort:** engineering + design person-months

| # | Idea | Reach | Impact | Confidence | Effort | **RICE** |
|---|---|:-:|:-:|:-:|:-:|:-:|
| A | **Pre-submission check with plain-language fixes** (8 rules on forms, SDKs, manifest) | 100% | 2 | 80% | 3 | **53** |
| B | **Data-safety form pre-filled from the SDK list** | 40% | 2 | 70% | 2 | **28** |
| C | Rewrite rejection emails: name the exact field and the fix | 46% | 1 | 80% | 1 | **37** |
| D | Interactive policy-onboarding course for new developers | 100% | 0.5 | 40% | 2 | **10** |
| E | Faster review for first-time developers | 100% | 0.5 | 50% | 6 | **4** |
| F | ML model that flags misleading store listings before review | 9% | 2 | 40% | 6 | **1** |
| G | "Talk to an expert" chat for rejected developers | 46% | 1 | 60% | 8 | **3** |
| H | Community forum answers linked from rejections | 46% | 0.5 | 30% | 1 | **7** |
| I | Pre-launch checklist PDF in the help centre | 100% | 0.5 | 30% | 0.5 | **30** |
| J | Block submission until every form is "complete" | 100% | 1 | 50% | 1 | **50** |

## Decision

**Build A as v1, with C as a fast follow. B goes in v1.1.**

- **A** has the highest score and attacks the root cause: problems are visible *before* submission but only reported *after* review.
- **C** is cheap and helps everyone who still gets rejected, including for issues A can't see. It reuses A's plain-language fix text.
- **B** is the best single fix for the #1 rejection reason, but it needs an SDK data-disclosure catalogue first. A's "worth checking" warning covers the gap in v1.

## Why not the others (yet)

| Idea | Reason |
|---|---|
| **J. Block until complete** | Scores well on paper, but "complete" isn't "correct". Blocking on checks with false positives would stop legitimate developers. We block only on two deterministic gates. |
| **I. Checklist PDF** | High reach, low confidence. People don't read checklists; they react to their own app's problems. |
| **F. Listing classifier** | The hard cases deserve human judgment, and a low-precision model would erode trust in every check. Revisit once A has proved the format. |
| **E, G** | Expensive, and they treat the symptom (slow or confusing rejection) rather than preventing it. |

## Trade-offs we accepted

1. **Warn, don't block.** Only the target-API and content-rating checks block, because they are 100% precise. Everything else is advice the developer can override.
2. **Precision over coverage.** We ship 8 checks we can measure, not 30 we can't. A check that cries wolf trains developers to ignore all of them.
3. **Explain the fix, not the policy.** Every finding names the field to change and the steps, with the policy link as a footnote.
