# Weekly engaged subscribers is 93% measurable

14 of 15 events in the Consumer subscription tree are logged. 1 event is in the schema but never fired. 2 logged events feed no metric.

![metric tree: 93% measurable](https://img.shields.io/badge/metric%20tree-93%25%20measurable-green)

| of leaves logged | events missing or silent | drivers with no signal | logged events that feed no metric |
|---:|---:|---:|---:|
| 93% | 1 | 0 of 7 | 2 |

**Wordwell**: Consumer subscription tree (chosen by keyword score). North star: **Weekly engaged subscribers**, Paying subscribers who complete three or more sessions in 7 days.

## What to log next

- **Check why 1 event never fires.** payment_failed is in the schema with zero volume. Either the tracking call is broken or the feature is unused.
- **Connect or retire 2 orphan events.** They are logged but feed no metric in the tree. Likely homes: voice_exercise_skipped under Content completion.

## The tree

```mermaid
flowchart TD
  ns(["Weekly engaged subscribers"])
  ns --> m0["New subscribers"]
  m0 --> m0d0("Installs and sign-ups")
  m0d0 --> m0d0e0["app_installed"]:::logged
  m0d0 --> m0d0e1["signup_completed"]:::logged
  m0 --> m0d1("Paywall conversion")
  m0d1 --> m0d1e0["paywall_viewed"]:::logged
  m0d1 --> m0d1e1["trial_started"]:::logged
  m0d1 --> m0d1e2["subscription_started"]:::logged
  ns --> m1["Weekly sessions per subscriber"]
  m1 --> m1d0("Content completion")
  m1d0 --> m1d0e0["lesson_started"]:::logged
  m1d0 --> m1d0e1["lesson_completed"]:::logged
  m1 --> m1d1("Habit loops")
  m1d1 --> m1d1e0["streak_extended"]:::logged
  m1d1 --> m1d1e1["reminder_opened"]:::logged
  ns --> m2["Renewal rate"]
  m2 --> m2d0("Renewals")
  m2d0 --> m2d0e0["subscription_renewed"]:::logged
  m2d0 --> m2d0e1["trial_converted"]:::logged
  m2 --> m2d1("Cancellations and billing")
  m2d1 --> m2d1e0["subscription_cancelled"]:::logged
  m2d1 --> m2d1e1["payment_failed"]:::silent
  ns --> m3["Referred subscribers"]
  m3 --> m3d0("Sharing and referrals")
  m3d0 --> m3d0e0["referral_sent"]:::logged
  m3d0 --> m3d0e1["referral_redeemed"]:::logged
  classDef logged fill:#6E4A2A,color:#ffffff,stroke:#5B3A1E
  classDef silent fill:#FBF8F2,color:#555555,stroke:#5B3A1E
  classDef missing fill:#FFFFFF,color:#B3261E,stroke:#B3261E,stroke-dasharray:4 3
  classDef unchecked fill:#FBF8F2,color:#111111,stroke:#5B3A1E,stroke-dasharray:3 2
```

| Input metric | Driver | Event | Status | Matched as |
|---|---|---|---|---|
| New subscribers | Installs and sign-ups | `app_installed` | logged | app_first_open |
| New subscribers | Installs and sign-ups | `signup_completed` | logged | account_created |
| New subscribers | Paywall conversion | `paywall_viewed` | logged | paywall_shown |
| New subscribers | Paywall conversion | `trial_started` | logged | free_trial_started |
| New subscribers | Paywall conversion | `subscription_started` | logged | subscription_purchased |
| Weekly sessions per subscriber | Content completion | `lesson_started` | logged | lesson_started |
| Weekly sessions per subscriber | Content completion | `lesson_completed` | logged | lesson_completed |
| Weekly sessions per subscriber | Habit loops | `streak_extended` | logged | streak_extended |
| Weekly sessions per subscriber | Habit loops | `reminder_opened` | logged | push_opened |
| Renewal rate | Renewals | `subscription_renewed` | logged | subscription_renewed |
| Renewal rate | Renewals | `trial_converted` | logged | trial_converted |
| Renewal rate | Cancellations and billing | `subscription_cancelled` | logged | subscription_cancelled |
| Renewal rate | Cancellations and billing | `payment_failed` | never fired | payment_failed |
| Referred subscribers | Sharing and referrals | `referral_sent` | logged | referral_sent |
| Referred subscribers | Sharing and referrals | `referral_redeemed` | logged | referral_redeemed |

## Features and the metric they move

| Feature | Driver |
|---|---|
| Streak freeze so a missed day does not break a habit | Habit loops |
| Smarter push reminders timed to when each learner usually practises | Habit loops |
| A new paywall with an annual plan first | Paywall conversion |
| Family plan that lets one subscriber gift up to five seats | Sharing and referrals |
| Offline lessons for commuters | Content completion |
| Leaderboards with friends | Sharing and referrals |

## Logged events that feed no metric

`voice_exercise_skipped`, `settings_opened`

<sub>Generated locally by [metric-tree](https://github.com/yashkkapilesh/metric-tree), part of the PM tools family.</sub>
