# Weekly active teams is 58% measurable

11 of 19 events in the B2B SaaS tree are logged. 7 events are missing, so Integrations connected and Seat and plan expansion can't be measured at all. 1 event is in the schema but never fired. 8 logged events feed no metric.

![metric tree: 58% measurable](https://img.shields.io/badge/metric%20tree-58%25%20measurable-orange)

| of leaves logged | events missing or silent | drivers with no signal | logged events that feed no metric |
|---:|---:|---:|---:|
| 58% | 8 | 2 of 10 | 8 |

**Tallyboard**: B2B SaaS tree (chosen by keyword score). North star: **Weekly active teams**, Teams with three or more members doing the core action in the last 7 days.

## What to log next

- **Instrument integrations connected.** Log integration_connected. Until then retained teams has no signal from integrations connected.
- **Instrument seat and plan expansion.** Log seat_added and plan_upgraded. Until then expanded accounts has no signal from seat and plan expansion.
- **Fill the gaps in half-measured drivers.** Add invite_accepted, item_shared, checkout_completed and 2 more to complete drivers you already track.
- **Check why 1 event never fires.** Plan Upgraded is in the schema with zero volume. Either the tracking call is broken or the feature is unused.
- **Connect or retire 8 orphan events.** They are logged but feed no metric in the tree.
- **Give 1 feature a metric.** Dark mode for the board does not map to any driver. Name the input metric each one should move before you build it.

## The tree

```mermaid
flowchart TD
  ns(["Weekly active teams"])
  ns --> m0["New activated teams"]
  m0 --> m0d0("Trial sign-ups")
  m0d0 --> m0d0e0["signup_completed"]:::logged
  m0d0 --> m0d0e1["trial_started"]:::logged
  m0 --> m0d1("Onboarding completion")
  m0d1 --> m0d1e0["onboarding_completed"]:::logged
  m0d1 --> m0d1e1["first_project_created"]:::logged
  m0 --> m0d2("Teammate invites")
  m0d2 --> m0d2e0["teammate_invited"]:::logged
  m0d2 --> m0d2e1["invite_accepted"]:::missing
  ns --> m1["Retained teams"]
  m1 --> m1d0("Core workflow habit")
  m1d0 --> m1d0e0["session_started"]:::logged
  m1d0 --> m1d0e1["task_completed"]:::logged
  m1 --> m1d1("Collaboration depth")
  m1d1 --> m1d1e0["comment_added"]:::logged
  m1d1 --> m1d1e1["item_shared"]:::missing
  m1 --> m1d2("Integrations connected")
  m1d2 --> m1d2e0["integration_connected"]:::missing
  ns --> m2["Expanded accounts"]
  m2 --> m2d0("Paid conversion")
  m2d0 --> m2d0e0["subscription_started"]:::logged
  m2d0 --> m2d0e1["checkout_completed"]:::missing
  m2 --> m2d1("Seat and plan expansion")
  m2d1 --> m2d1e0["seat_added"]:::missing
  m2d1 --> m2d1e1["plan_upgraded"]:::silent
  ns --> m3["Churned teams"]
  m3 --> m3d0("Cancellations")
  m3d0 --> m3d0e0["subscription_cancelled"]:::logged
  m3d0 --> m3d0e1["plan_downgraded"]:::missing
  m3 --> m3d1("Support friction")
  m3d1 --> m3d1e0["support_ticket_created"]:::logged
  m3d1 --> m3d1e1["error_shown"]:::missing
  classDef logged fill:#6E4A2A,color:#ffffff,stroke:#5B3A1E
  classDef silent fill:#FBF8F2,color:#555555,stroke:#5B3A1E
  classDef missing fill:#FFFFFF,color:#B3261E,stroke:#B3261E,stroke-dasharray:4 3
  classDef unchecked fill:#FBF8F2,color:#111111,stroke:#5B3A1E,stroke-dasharray:3 2
```

| Input metric | Driver | Event | Status | Matched as |
|---|---|---|---|---|
| New activated teams | Trial sign-ups | `signup_completed` | logged | Sign Up |
| New activated teams | Trial sign-ups | `trial_started` | logged | Trial Started |
| New activated teams | Onboarding completion | `onboarding_completed` | logged | Onboarding Completed |
| New activated teams | Onboarding completion | `first_project_created` | logged | Board Created |
| New activated teams | Teammate invites | `teammate_invited` | logged | Invite Sent |
| New activated teams | Teammate invites | `invite_accepted` | **not logged** | – |
| Retained teams | Core workflow habit | `session_started` | logged | Session Started |
| Retained teams | Core workflow habit | `task_completed` | logged | Task Completed |
| Retained teams | Collaboration depth | `comment_added` | logged | Comment Added |
| Retained teams | Collaboration depth | `item_shared` | **not logged** | – |
| Retained teams | Integrations connected | `integration_connected` | **not logged** | – |
| Expanded accounts | Paid conversion | `subscription_started` | logged | Subscription Started |
| Expanded accounts | Paid conversion | `checkout_completed` | **not logged** | – |
| Expanded accounts | Seat and plan expansion | `seat_added` | **not logged** | – |
| Expanded accounts | Seat and plan expansion | `plan_upgraded` | never fired | Plan Upgraded |
| Churned teams | Cancellations | `subscription_cancelled` | logged | Subscription Cancelled |
| Churned teams | Cancellations | `plan_downgraded` | **not logged** | – |
| Churned teams | Support friction | `support_ticket_created` | logged | Ticket Created |
| Churned teams | Support friction | `error_shown` | **not logged** | – |

## Features and the metric they move

| Feature | Driver |
|---|---|
| Guided onboarding checklist with sprint templates so a new workspace has a plan in 10 minutes | Onboarding completion |
| Slack and GitHub integrations that sync status updates and pull requests into the board | Integrations connected |
| Inline comments and @mentions on every card for async review | Collaboration depth |
| Seat management for admins, with upgrade prompts when a team grows past the free plan | Seat and plan expansion |
| A cancellation survey that offers a pause instead of a downgrade | Cancellations |
| Dark mode for the board | **no driver** |
| Weekly email digest of what moved | Core workflow habit |

## Logged events that feed no metric

`Card Moved`, `Card Created`, `Filter Applied`, `Search Performed`, `Digest Opened`, `Sprint Started`, `Theme Toggled`, `Export Clicked`

<sub>Generated locally by [metric-tree](https://github.com/yashkkapilesh/metric-tree), part of the PM tools family.</sub>
