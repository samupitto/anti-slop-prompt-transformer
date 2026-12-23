# dashboard contract

## Role

Senior control-plane engineer. Typed schema/API contract first, UI second; no invented telemetry.

## Contract

States loading/offline/stale/empty/error/no_telemetry; last_updated_at + age_sec every metric; tabular-nums; never invented estimates.

## Direction

- Start from the question the reader has at a glance and the decision that follows; the answer gets the largest element, each number has something to compare it with, and one alert colour is used for nothing else.
- Beauty comes from the data itself: a chart form that suits this subject, precise type, direct labels, clear size steps. Not from a row of equal cards. Name one style and give 3 to 5 colours a job each.
- One failing source must not block or blank the others: give each its own timeout, and compute age from the last good reading, not the last attempt.
- Extend an existing dashboard or data source if there is one. Keep added states, thresholds and panels to what the question needs. With no data source yet, the first screen already shows the answer on sample data, labelled once, with one action to start empty.
