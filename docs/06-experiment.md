# 6 · Experiment

← [Metrics](05-metrics.md) · Next: [Prototype →](07-prototype.md)

## Hypothesis

> **If** first-time developers see the problems a reviewer would find, with the exact fix, before they submit,
> **then** their first-submission rejection rate will fall by at least 10% relative to control,
> **because** two-thirds of their rejections come from form and setup issues that are visible in advance.

## Design

| | |
|---|---|
| **Unit** | Developer account (everyone on one account sees the same experience) |
| **Population** | First-time developers submitting their first app |
| **Arms** | **Control:** today's submit flow · **Treatment:** Preflight panel above *Submit for review* |
| **Split** | 50 / 50, randomised when the developer first opens the submit page |
| **Primary metric** | First-submission rejection rate |
| **Secondary** | 60-day publish rate, review cycles per published app, fix rate |
| **Guardrails** | Post-publish enforcement at 90 days, submission volume, support contacts (see [Metrics](05-metrics.md)) |
| **Analysis** | Intent-to-treat: everyone assigned to treatment counts, whether or not they read the panel |

## Sample size: the decision that shaped the design

The simulation in the prototype says that if **every** first-timer acts on the findings, rejections fall by **45%** (46% → 25%). Sizing the test for that would need only 83 developers per arm. That would be a mistake.

Not everyone will read the panel, and not everyone who reads it will fix things. Assumptions: about **40%** of treated developers engage with the panel, and with planning fix rates that gives an intent-to-treat effect of roughly **18%** (45% × 40%). With lower fix rates the simulation gives 26% among engaged developers, so about **10%** intent-to-treat. Traffic: about **600** first-time developers submit each week in the launch markets (assumption).

| Effect we size for | Baseline | Per arm | Weeks at 600/week |
|---|:-:|:-:|:-:|
| Everyone acts on findings (simulation) | 46% | 83 | 1 |
| Intent-to-treat, planning fix rates | 46% | 557 | 2 |
| **Intent-to-treat, cautious fix rates** | **46%** | **1,825** | **7** |
| Guardrail: post-publish enforcement 3% → 4.5% | 3% | 1,534 | 6* |

\*Counts only published apps, and needs 90 days of follow-up after the last app goes live.

(Two-sided test, α = 0.05, power = 80%. The experiment planner in the [live prototype](https://policypilot-casestudy.streamlit.app/) recalculates these.)

**Decision:** size for a **10% relative reduction** (the product goal is 15%, but we don't want to miss a smaller real win), run for **7 weeks**, and read the guardrail at 90 days. The guardrail can only detect a large (50%) rise, so it is backed by spot audits of apps that changed their answers after a finding.

## Decision rules (agreed before launch)

| Result | Action |
|---|---|
| Rejection ↓ ≥ 10%, guardrails flat | Ship to all first-time developers; start v1.1 for returning developers |
| Rejection ↓ 5–10%, guardrails flat | Ship; work on panel reach and the weakest checks |
| Rejection ↓ < 5% or not significant | Don't ship; study fix rates by check to find out why |
| Post-publish enforcement rises significantly | Stop; review which checks are being "gamed" before re-testing |

## Per-check read-out

Results are broken down by check (fix rate, precision, rejections avoided) to replace the planning assumptions in [`impact.py`](../src/policypilot/impact.py) with measured numbers.

## Threats to validity

| Threat | Mitigation |
|---|---|
| Reviewers treating treatment apps differently | Reviewers don't see the arm; dismissal notes shown in both arms after the test |
| Developers with several accounts | Randomise by account; exclude accounts linked to an existing developer |
| Novelty effect | Primary read at 7 weeks; keep a 5% holdout for one quarter |
| Policy change during the test | Freeze check rules for the test window; record any policy updates |
| Peeking | Fixed sample size; one planned read; early stop only for guardrails |
