<div align="center">

# 🛫 PolicyPilot

### Helping new app developers fix policy problems before they submit: a product case study from problem to launch

[![Live prototype](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://policypilot-casestudy.streamlit.app/)
[![CI](https://github.com/ArunVijayNura/policypilot/actions/workflows/ci.yml/badge.svg)](https://github.com/ArunVijayNura/policypilot/actions/workflows/ci.yml)
![Type](https://img.shields.io/badge/type-PM%20case%20study-6E3560)
![Domain](https://img.shields.io/badge/domain-app%20store%20policy%20%C2%B7%20developer%20experience-1f6feb)
![License](https://img.shields.io/badge/license-MIT-green)

**[▶ Try the prototype](https://policypilot-casestudy.streamlit.app/)** · **[Read the PRD](docs/04-prd.md)** · **[See the metrics](docs/05-metrics.md)**

</div>

---

## The problem in 30 seconds

App stores review every new app before it goes live. First-time developers fill in a stack of console forms (data safety, ads, audience, content rating, permissions), press *Submit*, and wait days to hear that something was wrong.

Discovery found the root cause is mostly **paperwork, not bad apps**: **46%** of first-time developers' first submissions are rejected (vs 20% for studios), and in **66%** of those rejections every problem was visible in the submission before it was sent. The cost is real: only **58%** of first-timers publish within 60 days after a first rejection, vs **97%** if approved.

**PolicyPilot** runs eight checks at the moment the developer is about to submit, finds the problems a reviewer would most likely reject for, and says in plain language exactly which field to change.

**Goal:** cut first-submission rejections for first-time developers by **15%**, with **no rise** in policy problems found after publishing.

<p align="center"><img src="docs/img/check.jpg" alt="PolicyPilot preflight panel" width="92%"></p>

## The case study, step by step

Each step is a short page, about a 2-minute read.

| | Step | What's inside | PM skill |
|:-:|---|---|---|
| 1 | **[Problem](docs/01-problem.md)** | Who's affected, how big it is, the goal, what's out of scope | Problem framing · sizing |
| 2 | **[Discovery](docs/02-discovery.md)** | Personas, first-submission journey map, five key findings | User empathy · research synthesis |
| 3 | **[Prioritisation](docs/03-prioritisation.md)** | Ten ideas scored with RICE; what we build, what we don't, and why | Prioritisation · trade-offs |
| 4 | **[PRD](docs/04-prd.md)** | Goals, user stories, requirements, edge cases, privacy, risks | Spec writing |
| 5 | **[Metrics](docs/05-metrics.md)** | North star, metric tree, guardrails, check-health metrics | Metric design |
| 6 | **[Experiment](docs/06-experiment.md)** | Hypothesis, intent-to-treat sizing, decision rules, threats | Experimentation |
| 7 | **[Prototype](docs/07-prototype.md)** | Live preflight panel with fixes you can try, plus PM views | Shipping · working with engineering |
| 8 | **[Launch & review](docs/08-launch-and-review.md)** | Shadow mode, rollout, checklist, mock post-launch review, roadmap | Go-to-market · iteration |

## Five decisions worth discussing

1. **Warn, don't block.** Only two checks that are 100% precise (target API, content rating) block submission. Everything else is advice a developer can dismiss with a reason, which the reviewer sees. → [Prioritisation](docs/03-prioritisation.md#trade-offs-we-accepted)
2. **North star is *compliant first launches*, not approval rate.** Approvals alone could rise just by reviewing less strictly. Apps that go live fast *and* are still live at 90 days is the outcome everyone wants. → [Metrics](docs/05-metrics.md#why-this-north-star)
3. **Precision over coverage.** Eight checks we can measure beat thirty we can't. One check (kids ads SDK) is right only 67% of the time, and the fix is better data, not a looser rule. → [Metrics](docs/05-metrics.md#check-health-metrics)
4. **Size the test for the effect people will actually see.** The simulation says 45% fewer rejections if everyone acts; with realistic reach that is ~10–18%. Sizing for 45% would have produced a 1-week test that proves nothing. → [Experiment](docs/06-experiment.md#sample-size-the-decision-that-shaped-the-design)
5. **Leave the hard cases to people.** Misleading listings and impersonation need judgment. A low-precision classifier there would erode trust in every other check. → [Prioritisation](docs/03-prioritisation.md#why-not-the-others-yet)

## The prototype

| Preflight panel: verdict, findings, fixes | Why first-time developers get rejected |
|---|---|
| <img src="docs/img/check.jpg" alt="Preflight check"> | <img src="docs/img/rejections.jpg" alt="Rejection reasons"> |

| Check quality and what-if impact | Experiment planner |
|---|---|
| <img src="docs/img/quality.jpg" alt="Check quality"> | <img src="docs/img/experiment.jpg" alt="Experiment planner"> |

**Under the hood:** synthetic data for 6,000 first submissions, eight rule-based checks that see only what a developer uploads (so their precision and recall can be measured honestly), a fix-rate simulation and a sample-size calculator, all tested in CI.

```bash
git clone https://github.com/ArunVijayNura/policypilot.git && cd policypilot
pip install -e ".[dev]"
pytest -q                     # 11 tests
streamlit run app/app.py      # open http://localhost:8501
```

## A note on honesty

Real app-review data isn't public. All numbers come from a [synthetic generator](src/policypilot/data.py) whose assumptions are written in the code. Personas are **illustrative composites**, and the post-launch review is a **mock** that shows the format, not real results. This is an independent case study about a *type* of product; it is not affiliated with, or endorsed by, any app store.

*Companion project:* [trustguard](https://github.com/ArunVijayNura/trustguard) looks at the same space from the reviewer's side.

## Repo map

```
docs/              the 8-step case study (start here)
app/app.py         live prototype (Streamlit)
src/policypilot/   data · checks · rejection analysis + what-if · experiment sizing
tests/             unit tests, run in CI
```

---

<sub>Built by [Arun Vijay](https://github.com/ArunVijayNura) · MIT licence</sub>
