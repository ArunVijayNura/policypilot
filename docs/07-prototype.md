# 7 · Prototype

← [Experiment](06-experiment.md) · Next: [Launch & review →](08-launch-and-review.md)

**[▶ Open the live prototype](https://policypilot-casestudy.streamlit.app/)**

The prototype is the **Preflight panel** from the [PRD](04-prd.md) (requirements E1–E3), plus the PM views used to decide what to build. It runs on synthetic data, so anyone can try it.

## What to try (2 minutes)

1. **🛫 Preflight check:** pick a sample app. The panel shows a verdict and each finding with *why* and *how to fix*.
2. **Fix it yourself.** Tick "'Contains ads' set to Yes" or "Targets the minimum API level" and watch the finding disappear and the verdict change. This is the moment the product is built around.
3. **📊 Why apps get rejected:** rejection reasons for first-time developers, split into what a check can see (blue) and what needs a human (grey).
4. **🎯 Check quality & impact:** precision and coverage for each check, then move the fix-rate sliders to see how many rejections could be avoided.
5. **🧪 Experiment planner:** change the effect you want to detect and watch the test length change.

![Preflight check](img/check.jpg)

## How it works

```mermaid
flowchart LR
    A[Submission<br/>manifest · SDK list · console forms] --> B[8 checks<br/>config-style rules]
    B --> C{Severity}
    C -->|Deterministic gate| D[Will block submission]
    C -->|High precision| E[Likely rejection]
    C -->|Inferred| F[Worth checking]
    D --> G[Verdict + plain-language fixes]
    E --> G
    F --> G
    G --> H[Developer fixes, dismisses or submits]
```

| Part | File | Notes |
|---|---|---|
| Synthetic data | [`data.py`](../src/policypilot/data.py) | 6,000 first submissions; mistake and catch rates written in the code |
| Checks | [`rules.py`](../src/policypilot/rules.py) | Each check sees only what the developer uploaded; the same rule runs on one app or a whole table |
| Analysis + what-if | [`impact.py`](../src/policypilot/impact.py) | Rejection reasons, check precision/recall, fix-rate simulation |
| Experiment sizing | [`experiment.py`](../src/policypilot/experiment.py) | Standard two-proportion formula, Python standard library only |
| Panel | [`app/app.py`](../app/app.py) | Streamlit |

## Honest limits of the checks

The checks can't see everything, and the prototype shows it:

- A privacy-policy link that is *present but broken* passes PP04 (it finds 66% of real privacy-policy issues). Checking the link is v1.1 (PP09).
- PP06 is right only 67% of the time, because unknown SDK versions are often fine.
- About 1 in 6 first-timer rejections involve a misleading listing, a broken app or impersonation. No form check can catch those.

## What I'd hand to engineering

This prototype is not production code. Its job is to make the PRD concrete, so console engineering, policy and review operations can react to something real. Production needs rules as config (X1), event logging joined to review outcomes (X2), deep links into each console form, and a per-check kill switch (X3).
