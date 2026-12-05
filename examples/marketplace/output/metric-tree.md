# Weekly completed rentals is 68% measurable

13 of 19 events in the Marketplace tree are logged. 6 events are missing, so Availability can't be measured at all. 3 logged events feed no metric.

![metric tree: 68% measurable](https://img.shields.io/badge/metric%20tree-68%25%20measurable-yellow)

| of leaves logged | events missing or silent | drivers with no signal | logged events that feed no metric |
|---:|---:|---:|---:|
| 68% | 6 | 1 of 11 | 3 |

**Moorings**: Marketplace tree (chosen by stated in the description). North star: **Weekly completed rentals**, Transactions between a buyer and a seller that complete without a dispute in a week.

## What to log next

- **Instrument availability.** Log availability_updated. Until then active listings has no signal from availability.
- **Fill the gaps in half-measured drivers.** Add app_installed, seller_contacted, seller_verified and 2 more to complete drivers you already track.
- **Connect or retire 3 orphan events.** They are logged but feed no metric in the tree. Likely homes: Map Panned under Search and discovery; Referral Link Copied under Buyer acquisition.

## The tree

```mermaid
flowchart TD
  ns(["Weekly completed rentals"])
  ns --> m0["Active buyers"]
  m0 --> m0d0("Buyer acquisition")
  m0d0 --> m0d0e0["buyer_signed_up"]:::logged
  m0d0 --> m0d0e1["app_installed"]:::missing
  m0 --> m0d1("Search and discovery")
  m0d1 --> m0d1e0["search_performed"]:::logged
  m0d1 --> m0d1e1["listing_viewed"]:::logged
  m0 --> m0d2("Purchase intent")
  m0d2 --> m0d2e0["listing_saved"]:::logged
  m0d2 --> m0d2e1["seller_contacted"]:::missing
  ns --> m1["Active listings"]
  m1 --> m1d0("Seller onboarding")
  m1d0 --> m1d0e0["seller_signed_up"]:::logged
  m1d0 --> m1d0e1["seller_verified"]:::missing
  m1 --> m1d1("Listing creation")
  m1d1 --> m1d1e0["listing_created"]:::logged
  m1d1 --> m1d1e1["listing_updated"]:::logged
  m1 --> m1d2("Availability")
  m1d2 --> m1d2e0["availability_updated"]:::missing
  ns --> m2["Match rate"]
  m2 --> m2d0("Requests and checkout")
  m2d0 --> m2d0e0["checkout_started"]:::missing
  m2d0 --> m2d0e1["booking_requested"]:::logged
  m2 --> m2d1("Seller acceptance")
  m2d1 --> m2d1e0["booking_accepted"]:::logged
  m2d1 --> m2d1e1["booking_declined"]:::logged
  m2 --> m2d2("Payment")
  m2d2 --> m2d2e0["payment_completed"]:::logged
  ns --> m3["Transaction quality"]
  m3 --> m3d0("Fulfilment")
  m3d0 --> m3d0e0["transaction_completed"]:::logged
  m3 --> m3d1("Trust and reviews")
  m3d1 --> m3d1e0["review_submitted"]:::logged
  m3d1 --> m3d1e1["dispute_opened"]:::missing
  classDef logged fill:#6E4A2A,color:#ffffff,stroke:#5B3A1E
  classDef silent fill:#FBF8F2,color:#555555,stroke:#5B3A1E
  classDef missing fill:#FFFFFF,color:#B3261E,stroke:#B3261E,stroke-dasharray:4 3
  classDef unchecked fill:#FBF8F2,color:#111111,stroke:#5B3A1E,stroke-dasharray:3 2
```

| Input metric | Driver | Event | Status | Matched as |
|---|---|---|---|---|
| Active buyers | Buyer acquisition | `buyer_signed_up` | logged | Guest Signed Up |
| Active buyers | Buyer acquisition | `app_installed` | **not logged** | – |
| Active buyers | Search and discovery | `search_performed` | logged | Search Performed |
| Active buyers | Search and discovery | `listing_viewed` | logged | Boat Viewed |
| Active buyers | Purchase intent | `listing_saved` | logged | Favorite Added |
| Active buyers | Purchase intent | `seller_contacted` | **not logged** | – |
| Active listings | Seller onboarding | `seller_signed_up` | logged | Host Signed Up |
| Active listings | Seller onboarding | `seller_verified` | **not logged** | – |
| Active listings | Listing creation | `listing_created` | logged | Listing Published |
| Active listings | Listing creation | `listing_updated` | logged | Listing Edited |
| Active listings | Availability | `availability_updated` | **not logged** | – |
| Match rate | Requests and checkout | `checkout_started` | **not logged** | – |
| Match rate | Requests and checkout | `booking_requested` | logged | Booking Requested |
| Match rate | Seller acceptance | `booking_accepted` | logged | Booking Accepted |
| Match rate | Seller acceptance | `booking_declined` | logged | Booking Declined |
| Match rate | Payment | `payment_completed` | logged | Payment Succeeded |
| Transaction quality | Fulfilment | `transaction_completed` | logged | Trip Completed |
| Transaction quality | Trust and reviews | `review_submitted` | logged | Review Left |
| Transaction quality | Trust and reviews | `dispute_opened` | **not logged** | – |

## Features and the metric they move

| Feature | Driver |
|---|---|
| Instant book for verified hosts so renters skip the wait for acceptance | Seller onboarding |
| Identity verification and a damage deposit held in escrow to build trust on both sides | Seller onboarding |
| Map search with harbour filters and saved boats | Search and discovery |
| Host calendar sync with Google Calendar to keep availability fresh | Availability |
| Two-way reviews after every trip | Fulfilment |
| A referral credit for renters who bring a friend | Buyer acquisition |

## Logged events that feed no metric

`Map Panned`, `Date Picker Opened`, `Referral Link Copied`

<sub>Generated locally by [metric-tree](https://github.com/yashkkapilesh/metric-tree), part of the PM tools family.</sub>
