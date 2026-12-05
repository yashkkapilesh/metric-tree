# Weekly active integrations is 55% measurable

6 of 11 events in the Developer tool tree are logged. 5 events are missing, so Teammates and Plan limits can't be measured at all. 2 logged events feed no metric.

![metric tree: 55% measurable](https://img.shields.io/badge/metric%20tree-55%25%20measurable-orange)

| of leaves logged | events missing or silent | drivers with no signal | logged events that feed no metric |
|---:|---:|---:|---:|
| 55% | 5 | 2 of 6 | 2 |

**Hookline**: Developer tool tree (chosen by keyword score). North star: **Weekly active integrations**, Projects that make a successful production API call in the last 7 days.

## What to log next

- **Instrument teammates.** Log teammate_invited. Until then team adoption has no signal from teammates.
- **Instrument plan limits.** Log usage_limit_reached and plan_upgraded. Until then paid usage has no signal from plan limits.
- **Fill the gaps in half-measured drivers.** Add first_api_call and production_enabled to complete drivers you already track.
- **Connect or retire 2 orphan events.** They are logged but feed no metric in the tree. Likely homes: docs.searched under Developer sign-ups.

## The tree

```mermaid
flowchart TD
  ns(["Weekly active integrations"])
  ns --> m0["Activated projects"]
  m0 --> m0d0("Developer sign-ups")
  m0d0 --> m0d0e0["signup_completed"]:::logged
  m0 --> m0d1("Time to first call")
  m0d1 --> m0d1e0["api_key_created"]:::logged
  m0d1 --> m0d1e1["sdk_installed"]:::logged
  m0d1 --> m0d1e2["first_api_call"]:::missing
  ns --> m1["Production usage"]
  m1 --> m1d0("API reliability")
  m1d0 --> m1d0e0["api_call_succeeded"]:::logged
  m1d0 --> m1d0e1["api_call_failed"]:::logged
  m1 --> m1d1("Feature breadth")
  m1d1 --> m1d1e0["webhook_configured"]:::logged
  m1d1 --> m1d1e1["production_enabled"]:::missing
  ns --> m2["Team adoption"]
  m2 --> m2d0("Teammates")
  m2d0 --> m2d0e0["teammate_invited"]:::missing
  ns --> m3["Paid usage"]
  m3 --> m3d0("Plan limits")
  m3d0 --> m3d0e0["usage_limit_reached"]:::missing
  m3d0 --> m3d0e1["plan_upgraded"]:::missing
  classDef logged fill:#6E4A2A,color:#ffffff,stroke:#5B3A1E
  classDef silent fill:#FBF8F2,color:#555555,stroke:#5B3A1E
  classDef missing fill:#FFFFFF,color:#B3261E,stroke:#B3261E,stroke-dasharray:4 3
  classDef unchecked fill:#FBF8F2,color:#111111,stroke:#5B3A1E,stroke-dasharray:3 2
```

| Input metric | Driver | Event | Status | Matched as |
|---|---|---|---|---|
| Activated projects | Developer sign-ups | `signup_completed` | logged | user.signed_up |
| Activated projects | Time to first call | `api_key_created` | logged | api_key.created |
| Activated projects | Time to first call | `sdk_installed` | logged | cli.installed |
| Activated projects | Time to first call | `first_api_call` | **not logged** | – |
| Production usage | API reliability | `api_call_succeeded` | logged | request.succeeded |
| Production usage | API reliability | `api_call_failed` | logged | request.failed |
| Production usage | Feature breadth | `webhook_configured` | logged | endpoint.created |
| Production usage | Feature breadth | `production_enabled` | **not logged** | – |
| Team adoption | Teammates | `teammate_invited` | **not logged** | – |
| Paid usage | Plan limits | `usage_limit_reached` | **not logged** | – |
| Paid usage | Plan limits | `plan_upgraded` | **not logged** | – |

## Features and the metric they move

| Feature | Driver |
|---|---|
| A five-minute quickstart that gets a first signed request delivered from the CLI | Time to first call |
| Delivery logs with replay for failed requests | API reliability |
| Organization accounts with roles so a whole team can share projects | Teammates |
| Alerts when a project hits its monthly request limit | API reliability |

## Logged events that feed no metric

`docs.searched`, `delivery.replayed`

<sub>Generated locally by [metric-tree](https://github.com/yashkkapilesh/metric-tree), part of the PM tools family.</sub>
