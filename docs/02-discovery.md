# 2 · Discovery

← [Problem](01-problem.md) · Next: [Prioritisation →](03-prioritisation.md)

> **Note:** the personas and quotes below are **illustrative composites**, written from public developer forums, help-community threads and common complaints about app review. They are not records of real interviews. In a real project, this step would be 8–12 developer interviews, a review-queue sample and a support-ticket analysis.

## Discovery plan

| Question | Method |
|---|---|
| Why do first submissions get rejected? | Tag a sample of rejections by root cause |
| Which causes are visible before submission? | Map each cause to the data the console already holds |
| What happens to developers after a rejection? | Funnel: rejected → resubmitted → published, by developer type |
| How do developers experience the rejection? | Interviews and support-ticket review (illustrative here) |

## Personas

### Ananya: first-time solo developer (40% of new submissions)
Built a habit-tracker app over three months of weekends.
- **Goal:** get the app live and share it with friends
- **Behaviour:** fills in console forms in one sitting, guessing at the data-safety questions
- **Pain:** *"The rejection said 'data safety' and linked a long policy page. I don't collect any data… do I?"*
- **Quit trigger:** a second rejection after she thought she'd fixed it

### Kiran: returning indie developer (38%)
Has three small games live; ships a new one every few months.
- **Pain:** *"The rules changed since my last app. I only found out about account deletion when I got rejected."*

### Studio release manager (22%)
Has a pre-launch checklist and a compliance contact.
- **Pain:** small, but the checklist is manual and goes out of date

### Ravi: app reviewer (internal user)
- **Pain:** *"I write the same rejection note about the ads label ten times a day."*
- **Need:** fewer avoidable rejections, so time goes to the hard cases (impersonation, misleading claims)

## Journey map: first-time developer, first submission

| Stage | Doing | Feeling | Drop-off risk |
|---|---|---|---|
| Set up listing | Writes description, uploads screenshots | 😀 Excited | Low |
| Fill in app-content forms | Data safety, ads, audience, content rating | 😐 Confused | Guesses answers |
| Submit | Presses *Submit for review* | 🙂 Hopeful | — |
| Wait | 2–3 days | 😬 Anxious | — |
| Rejected | Reads a short policy reference | 😟 Lost | **Fix is unclear** |
| Fix and resubmit | Changes something, waits again | 😕 Frustrated | **42% of rejected first-timers don't publish in 60 days** |

## Key findings

1. **Rejections are mostly paperwork.** For first-timers, the top three reasons are a data-safety form that doesn't match the SDKs (26% of rejections), a missing or broken privacy policy (19%) and no account-deletion path (19%).
2. **Two-thirds are visible in advance.** In 66% of first-timers' rejections, every issue the reviewer found could have been flagged from the forms, SDK list or manifest.
3. **The cost lands on new developers.** Rejection rates are 46% for first-timers vs 20% for studios, and a first rejection cuts the 60-day publish rate from 97% to 58%.
4. **The rejection message is the real problem.** Developers don't know *which field* to change. Many fix the wrong thing and get rejected again (2.6 review cycles on average).
5. **Some problems truly need people.** Misleading listings, broken apps and impersonation cause about 1 in 6 first-timer rejections and can't be judged from forms.

## Opportunity statement

> **How might we show new developers the problems a reviewer would find, before they submit, in words that tell them exactly what to change?**
