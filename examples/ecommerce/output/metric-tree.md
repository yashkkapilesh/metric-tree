# Weekly orders delivered is 80% measurable

12 of 15 events in the Ecommerce tree are logged. 3 events are missing. 2 logged events feed no metric.

![metric tree: 80% measurable](https://img.shields.io/badge/metric%20tree-80%25%20measurable-green)

| of leaves logged | events missing or silent | drivers with no signal | logged events that feed no metric |
|---:|---:|---:|---:|
| 80% | 3 | 0 of 8 | 2 |

**Kilnworks**: Ecommerce tree (chosen by keyword score). North star: **Weekly orders delivered**, Orders delivered to customers in a week, net of returns.

## What to log next

- **Fill the gaps in half-measured drivers.** Add recommendation_clicked, order_delivered and email_clicked to complete drivers you already track.
- **Connect or retire 2 orphan events.** They are logged but feed no metric in the tree. Likely homes: Size Guide Opened under Product page views; Newsletter Signup under Re-engagement.

## The tree

```mermaid
flowchart TD
  ns(["Weekly orders delivered"])
  ns --> m0["Store sessions"]
  m0 --> m0d0("Product discovery")
  m0d0 --> m0d0e0["product_list_viewed"]:::logged
  m0d0 --> m0d0e1["products_searched"]:::logged
  m0 --> m0d1("Product page views")
  m0d1 --> m0d1e0["product_viewed"]:::logged
  ns --> m1["Conversion rate"]
  m1 --> m1d0("Add to cart")
  m1d0 --> m1d0e0["product_added"]:::logged
  m1d0 --> m1d0e1["cart_viewed"]:::logged
  m1 --> m1d1("Checkout completion")
  m1d1 --> m1d1e0["checkout_started"]:::logged
  m1d1 --> m1d1e1["payment_info_entered"]:::logged
  m1d1 --> m1d1e2["order_completed"]:::logged
  ns --> m2["Average order value"]
  m2 --> m2d0("Basket building")
  m2d0 --> m2d0e0["coupon_applied"]:::logged
  m2d0 --> m2d0e1["recommendation_clicked"]:::missing
  ns --> m3["Repeat purchase rate"]
  m3 --> m3d0("Delivery experience")
  m3d0 --> m3d0e0["order_shipped"]:::logged
  m3d0 --> m3d0e1["order_delivered"]:::missing
  m3 --> m3d1("Returns")
  m3d1 --> m3d1e0["return_requested"]:::logged
  m3 --> m3d2("Re-engagement")
  m3d2 --> m3d2e0["product_added_to_wishlist"]:::logged
  m3d2 --> m3d2e1["email_clicked"]:::missing
  classDef logged fill:#6E4A2A,color:#ffffff,stroke:#5B3A1E
  classDef silent fill:#FBF8F2,color:#555555,stroke:#5B3A1E
  classDef missing fill:#FFFFFF,color:#B3261E,stroke:#B3261E,stroke-dasharray:4 3
  classDef unchecked fill:#FBF8F2,color:#111111,stroke:#5B3A1E,stroke-dasharray:3 2
```

| Input metric | Driver | Event | Status | Matched as |
|---|---|---|---|---|
| Store sessions | Product discovery | `product_list_viewed` | logged | Product List Viewed |
| Store sessions | Product discovery | `products_searched` | logged | Products Searched |
| Store sessions | Product page views | `product_viewed` | logged | Product Viewed |
| Conversion rate | Add to cart | `product_added` | logged | Product Added |
| Conversion rate | Add to cart | `cart_viewed` | logged | Cart Viewed |
| Conversion rate | Checkout completion | `checkout_started` | logged | Checkout Started |
| Conversion rate | Checkout completion | `payment_info_entered` | logged | Payment Info Entered |
| Conversion rate | Checkout completion | `order_completed` | logged | Order Completed |
| Average order value | Basket building | `coupon_applied` | logged | Coupon Applied |
| Average order value | Basket building | `recommendation_clicked` | **not logged** | – |
| Repeat purchase rate | Delivery experience | `order_shipped` | logged | Order Shipped |
| Repeat purchase rate | Delivery experience | `order_delivered` | **not logged** | – |
| Repeat purchase rate | Returns | `return_requested` | logged | Order Refunded |
| Repeat purchase rate | Re-engagement | `product_added_to_wishlist` | logged | Product Added to Wishlist |
| Repeat purchase rate | Re-engagement | `email_clicked` | **not logged** | – |

## Features and the metric they move

| Feature | Driver |
|---|---|
| Faster checkout with express pay and saved addresses | Checkout completion |
| Bundles on product pages ("complete the set") to raise basket size | Product page views |
| Order tracking page with delivery updates by email | Delivery experience |
| Self-serve returns and exchanges | Returns |
| Wishlist reminders when a sold-out piece is restocked | Re-engagement |

## Logged events that feed no metric

`Size Guide Opened`, `Newsletter Signup`

<sub>Generated locally by [metric-tree](https://github.com/yashkkapilesh/metric-tree), part of the PM tools family.</sub>
