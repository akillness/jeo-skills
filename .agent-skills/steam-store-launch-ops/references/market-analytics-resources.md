# Steam Market Analytics & Benchmarking Resources

External Steam observation, estimation, and indie benchmarking sources to support `steam-store-launch-ops` packets. Always separate authoritative Steamworks telemetry from third-party estimates.

## Curated Resources, ToS & Accuracy Gates

| Resource | URL | What It Provides | Mandatory Usage & Accuracy Gate |
| --- | --- | --- | --- |
| SteamDB | <https://steamdb.info> | Public Steam concurrent player counts (CCU), follower/wishlist ranks, price & discount history, depot/patch updates, and event timing. | Respect site ToS and rate limits (**no automated bulk scraping**). Data reflects public storefront observations, not private Steamworks impressions, wishlists, or net payouts. |
| Gamalytic | <https://gamalytic.com> | Estimated Steam unit sales, owners, revenue, review ratios, and comp-set distributions. | **CRITICAL CAVEAT: Treat strictly as directional estimates, NOT ground truth!** Models rely on review counts, regional pricing assumptions, and Boxleiter-style multipliers; error margins widen sharply for low-review titles, free-to-play games, bundles, key redemptions, or deep-discount launches. Never report Gamalytic figures as audited revenue, investor guarantees, or exact forecasts. |
| How To Market A Game | <https://howtomarketagame.com> | Indie Steam marketing case studies, store-page tear-downs, wishlist velocity studies, and Next Fest / genre benchmarks. | Treat published benchmarks as **directional genre heuristics**, not laws or guarantees. Cite the article title/date and check whether market saturation, algorithm updates, or your sub-genre have shifted since publication. |

## Offline Evidence Hierarchy

When completing `wishlist-signal-check`, `page-promise-audit`, `demo-readiness-gate`, or `event-timing-workback`, rank evidence in this strict order:

| Tier | Source Type | Examples | How to Weight in a Packet |
| --- | --- | --- | --- |
| **Tier 1 — Authoritative** | First-party Steamworks telemetry | Store impressions, click-through rate, UTM breakdowns, wishlist adds/deletes, demo median playtime & player count, actual refunds/net revenue. | Primary basis for conversion vs traffic diagnoses and launch decisions. |
| **Tier 2 — Public Observation** | Direct storefront / `steamdb.info` history | CCU curves, public review count/sentiment, follower rank trends, historical price points, discount cadence, patch frequency. | Strong signal for timing, pricing comps, and competitor post-launch durability. |
| **Tier 3 — Directional Estimates & Heuristics** | `gamalytic.com` bands & `howtomarketagame.com` studies | Estimated owner/revenue ranges, genre median wishlist thresholds, Next Fest benchmark percentiles. | Use only to frame **plausible ranges** and sanity-check scope/budget; flag uncertainty explicitly. |

## Offline Comp-Set Benchmarking Checklist

- [ ] **Build a fair comp set (5–10 titles)**: Match sub-genre, visual/production fidelity, target price tier, and recent release window (avoid comparing a small solo indie solely against breakout outliers).
- [ ] **Check discount & bundle history first (`steamdb.info`)**: Never read raw review velocity without confirming whether a spike came from a 50%–80% sale, Humble bundle, or Steam Featured slot.
- [ ] **Compare launch week vs 90-day tail**: Separate front-loaded hype from sustainable organic demand and review sentiment stability.
- [ ] **Express estimates as wide ranges**: When citing `gamalytic.com`, preserve low/high uncertainty bounds and label them `estimated` (never single exact dollar claims).
- [ ] **Close the loop into one Steam Launch Packet**: Convert observations into one bounded action (`page rewrite brief`, `screenshot reorder brief`, `tag audit`, `demo readiness checklist`, or `event timing decision memo`) rather than sprawling marketing guesses.
