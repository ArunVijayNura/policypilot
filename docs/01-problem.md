# 1 · Problem

← [Back to overview](../README.md) · Next: [Discovery →](02-discovery.md)

## The one-line problem

> **New app developers get rejected at review for form and setup mistakes they could have fixed in minutes, and many of them never publish at all.**

## Context

App stores review every new app before it goes live. Developers fill in a set of console forms (data safety, content rating, ads, target audience, permission declarations) and upload a build. If anything is wrong, a reviewer rejects the submission days later, often with a short policy reference.

Experienced studios know the rules. First-time developers usually don't. To them, a rejection feels like a wall, not a to-do list.

## What the data shows

From 6,000 first submissions of new apps ([synthetic data](#about-the-data)):

| Signal | Number |
|---|---|
| First submissions **rejected**: first-time developers | **46%** |
| … returning indie developers / studios | 28% / 20% |
| First-time developers' rejections caused **only by issues an automated check can see** | **66%** |
| First-timers who **publish within 60 days** after a first rejection | **58%** (vs 97% if approved first time) |
| Median days to publish for first-timers: rejected vs approved | **12.1 vs 2.2** |
| Review cycles for a rejected first-timer | 2.6 on average |

The second and third rows are the key insight. **Most rejections are paperwork, not bad apps, and the paperwork is visible before submission.** Yet the developer only learns about it after a full review cycle.

## Why now

- **The signals already exist.** The manifest, SDK list and console forms are all in hand at the moment the developer presses *Submit*. Nobody checks them against each other.
- **Policy keeps changing.** Data-safety forms, account-deletion rules and target-API deadlines are recent and confusing, so mistakes keep growing.
- **Review time is expensive.** Every avoidable rejection costs a reviewer a second (and third) look at the same app.

## Who has the problem

| User | Pain |
|---|---|
| **First-time developer** | "I got rejected and I don't understand what to change." |
| **App reviewer** | "Half my queue is the same five form mistakes." |
| **Developer-support team** | "Most tickets after a rejection are 'what does this policy mean?'" |
| **Store leadership** | "We want more good new apps, without letting risky ones through." |

## Goal

**Cut first-submission rejections for first-time developers by 15% (46% → ~39%) within two quarters, with no rise in policy problems found after publishing.**

## Out of scope

- Changing the policies themselves or how strict review is
- Judging the store listing or app behaviour (misleading claims, broken apps): that stays with human reviewers
- Post-publish enforcement and appeals

## About the data

Real submission data isn't public. The numbers come from the project's [synthetic generator](../src/policypilot/data.py), whose assumptions (mistake rates by developer type, review catch rates) are written in the code. Treat them as a realistic illustration of the problem's shape, not as facts about any real app store.
