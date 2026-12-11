# 5 · Metrics

← [PRD](04-prd.md) · Next: [Experiment →](06-experiment.md)

## Metric tree

```mermaid
flowchart TD
    NS["⭐ North star<br/><b>Compliant first launches</b><br/>new developers' apps published within 30 days<br/>and still live after 90 days"]
    NS --> A["First-submission approval rate<br/>(first-time developers)"]
    NS --> B["Publish after a rejection<br/>(resubmit and pass)"]
    NS --> C["Still live at 90 days<br/>(no post-publish removal)"]
    A --> I1["Preflight reach<br/>% of submissions where the panel was seen"]
    A --> I2["Fix rate<br/>% of findings fixed before submitting"]
    A --> I3["Check precision<br/>% of firings that were real issues"]
    B --> I4["Review cycles per published app"]
    C --> I5["Post-publish enforcement rate"]
```

## Why this north star

**Compliant first launches** joins speed and safety. Counting only *approvals* could be gamed by looser review. Counting only *speed to publish* ignores apps removed later. An app that goes live fast **and** stays live is a good outcome for the developer, the users and the store.

## Metric definitions

| Metric | Definition | Current | Target |
|---|---|---|---|
| **First-submission rejection** | First-time developers' first submissions rejected ÷ first submissions | 46% | ~39% |
| **60-day publish rate** | First-time developers with the app live within 60 days ÷ first-time developers who submitted | 79% | 82% |
| **Preflight reach** | Submissions where the panel was viewed ÷ submissions | — | 90% |
| **Fix rate** | Findings resolved before submitting ÷ findings shown | — | 70% blocking/likely, 40% worth checking |
| **Check precision** | Firings where the issue was real (confirmed by review or audit) ÷ firings | 67–100% by check | ≥ 80% (except "worth checking") |

## Guardrails (must not get worse)

| Guardrail | Why | Threshold |
|---|---|---|
| Post-publish enforcement rate (90 days) | Fewer rejections must not mean more bad apps getting through | No significant rise vs control |
| Reviewer time per submission | Dismissal notes must not slow review | Flat |
| Submission volume | A scary panel could make people give up before submitting | No drop vs control |
| Developer support contacts per submission | The panel should answer questions, not create them | Flat or down |

## Check health metrics

| Check | Fires on | Real issue when fired | Real issues found |
|---|:-:|:-:|:-:|
| PP01 Target API | 4% | 100% | 100% |
| PP03 Sensitive permission | 2% | 100% | 61% |
| PP04 Privacy policy | 5% | 95% | 66% |
| PP06 Kids ads SDK | 4% | **67%** | 100% |
| PP08 Data safety | 9% | 83% | 60% |

PP06 is below the 80% bar because "unknown" SDK versions are often fine. The fix is better SDK catalogue data, not a looser rule. (Full table in the [prototype](07-prototype.md).)

## Counter-metric thinking

- **If rejections drop but post-publish enforcement rises,** developers may be "fixing" forms without changing the app (for example, ticking "data collected" while hiding what). We'd add spot audits on apps that changed answers after a finding.
- **If fix rates are high but rejections don't move,** the checks are catching the wrong things. We'd re-tag a sample of rejections and add checks for the new top reasons.
