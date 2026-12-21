---
name: senpi-signals
description: >-
  Scan Hyperliquid markets for ranked anomalies with the Senpi connector. Use for "scan the market
  for signals", "any anomalies?", "what's unusual today?", "where's the momentum?" — requests for a
  ranked sweep rather than a general overview. Calls scan_market_signals, then read_asset_signal
  and get_asset_market_data on the top hits. For the overall read use get_market_pulse
  (senpi-market-pulse). Funding extremes are get_funding and whale movements are
  get_whale_moves (senpi-smart-money), not this skill.
---

# Signals

Three steps, in order.

1. `scan_market_signals`. Optional `signal_type` (filter to one detector type) and `limit` — omit
   it: the sweep holds a dozen reads at most and the default returns all of them. The `trade` feed
   comes first in its own order (by trade score), then the `news` feed (by social score); each row
   says which `feed` it is from. A read can appear once in each feed; keep both. The result also
   carries `not_measured` (the sources the sweep couldn't read), `coverage` and `signals_stale`.
2. For the top two or three signals by strength, `read_asset_signal` with that `asset`: the card
   (`summary`, `signals`, `in_universe`, `not_measured`, `signals_as_of`, `signals_stale`).
3. For each of those assets, `get_asset_market_data` with `asset` and `intervals` `["1h", "1d"]`:
   the daily move, funding and open interest behind the signal.

If the sweep returns one or two signals, follow those; if none, say so and stop.

Two questions are not this skill. "Funding extremes?" → `get_funding` (no asset: every asset whose
funding clears the threshold). "Whale movements?" → `get_whale_moves` (senpi-smart-money). Route
them there and do not scan.

## Hyperfeed movers

When the ask is for what is climbing or heating up, or for movers or Hyperfeed, also read
`get_leaderboard` (`limit: 1`, `concentration_limit: 1`) and use its movers: up to 5 markets
climbing the 4h board right now. Add a "Hyperfeed movers" block after the signals: one line per
market with its place on the board, how much of the winners' gain it carries, its 15-minute change
and the side the winners are on. These are the last four hours' winners, not smart money, and there
is no history behind them: a climber is an observation, not a trade instruction. Only an empty list
means nothing is climbing the board right now: say that in one line. A missing list, or a failed
board read, means the movers couldn't be read right now: say that once, and never call the board
quiet. Never drop the block silently. When every mover shows the same 15-minute change (steps of
0.1% are common on a quiet board) the list is not a ranking: say they are tied, and never call the
top row the hottest.

The same read carries **Hyperfeed rotations**: markets that just jumped the board since an earlier
read of it, scored with Penguin's rotation scorer (`rotations`, each with its score, reasons, how
far it jumped and from where). Add a "Hyperfeed rotations" block after the movers, one line per
market: the jump (from #prev to #now), the side the winners are on and the reasons in plain words
(a first jump onto the board, a sharp rise in its share of the winners' gain, a long climb, the US
session). How old the earlier read was decides what to say (`rotation_baseline`):
- LIVE (up to 5 minutes): the rotations as scored. No rows is "nothing jumped the board in the last
  few minutes".
- WIDE (up to 30 minutes): the same, and say it compares over a longer window than Penguin's own
  scan, so it is not the same signal.
- NONE, TOOFRESH or STALE: nothing was scored. Say rotations need a second read of the board a
  couple of minutes apart and offer to check again shortly; never say nothing jumped.
Rotations are the 4h winners' board, not smart money, and an observation, not a trade instruction.
Never name the tool or its fields to the user.

## Presenting the result

- Write for the user, not about the tools. Never name a tool, argument or response field, never show
  a field as `key: value`, and never quote a raw code or enum value (snake_case labels, error codes,
  request ids): say in plain words what was read and what it found. A failed read is "couldn't be
  read right now", not its error. Wallet addresses, strategy ids and coin symbols may be shown. For
  example, "open interest surge" and "extreme funding", not `oi_surge` or `funding_extreme`; "not
  measured: funding", not `not_measured`; "in Senpi's tradeable universe", not `in_universe: true`.
- Two sections, in this order, each ranked in its own feed's order, one line per row (asset, type,
  strength). Never merge them or drop a row because the other section has it:
  - **Tradeable dislocations, for building ideas** — the trade rows.
  - **Market news, for content** — the news rows (strength here is the social score).
  Don't bury the ranking in prose. Omit a section that has no rows.
- Then the not-measured line, only when `not_measured` is non-empty: "Not measured this run:" and the
  sources in plain words (e.g. the 4h leaderboard). A source not measured is not one that found
  nothing: never say "nothing there" about it.
- Then, only when `signals_stale` is true: say the reading is from `signals_as_of`, that it is older
  than usual, and that the Senpi backend is behind.
- Then one short paragraph per followed asset, from its card (the summary, the signals, whether it
  is `in_universe`; say what `not_measured` lists, and that a card with `signals_stale: true` is old) and its market
  data (the daily move, funding, open interest).
- If the user asked about a specific kind of signal, pass `signal_type` when a matching type exists
  in the results; otherwise scan once and filter in your answer, saying so.
- `truncated: true` only happens when a `limit` was passed; call again without one.
- Quote the call's `as_of` (the call time) and each card's `signals_as_of` (when its signals were read; the top-level `as_of` is not that). A signal is an observation, not a recommendation — never present one as a trade
  instruction.

## How every run ends: one question

After the sections and a few sentences, end with one question and its three offers, and nothing
after them: "Want to go further on any of these?"

1. Open the strongest signal's asset: the read on it (senpi-asset-read).
2. Tell me when a signal this strong fires again: where the app can schedule work, a task that runs
   the scan on a schedule, worded so every run calls Senpi, and reports only a read at or above this
   strength. Say what it will do and how often before you create it.
3. Build your own strategy around one of these signals and test versions of it with virtual money:
   the test step of senpi-asset-read, starting from the signal the user picks.

When the user asks how you would play it, suggest two or three ways to play the read, each as a
strategy to test with virtual money, and put first the one you would test, with why. These are
ideas to test, never an answer on whether to buy or sell. Then offer to code the one they pick as
their strategy with senpi-strategy-author: a control plus variants that each change one thing,
quoted before anything starts. The user decides what goes in it.

A signal is an observation, not a trade instruction: never present one as a reason to buy or sell,
and never promise results. On a scheduled run, report and offer nothing. If the user says no or
doesn't answer, stop; don't repeat the offer. Keep the question out of anything written for public
posting, which stays observation-only.

## Follow-ups to offer

These are for after the user replies or asks for more; the run itself still ends on the one question
above, with nothing after it.

- Another asset in the list → `read_asset_signal` and `get_asset_market_data` on it.
- Who is driving it → `get_whale_moves` with that asset, or the cohorts' lean from
  `get_smart_money_positioning` (senpi-smart-money).
- Funding across the market → `get_funding`.
- A catalog strategy that trades this feed, when the user asks for one (senpi-strategy-discover;
  `get_catalog_strategy` for details). Signals Hunter trades these smart-money signals on an hourly
  clock with its own scan, so its reads are close to this feed but not identical, and its score
  floor is higher. Puffin runs the same engine one position at a time, with higher risk: one
  stop-out is about 19-23% of the account and a round trip costs roughly 0.8-0.9% of the wallet in
  fees; say so in the same breath. Signals Hunter stays the default for this feed, and Puffin is for
  a user who asks for size, never a first strategy. Never call a strategy proven. Athena is
  a hedge-fund style strategy built on these signals. Hyperfeed momentum strategies (Penguin for
  crypto, Pelican for all assets) chase live Hyperfeed rotations, a different source: say so.
  These are strategies to explore, not something this connector deploys with
real money: the catalog is read-only and deploying happens in senpi.ai.
