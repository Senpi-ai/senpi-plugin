---
name: senpi-strategy-discover
description: >-
  Help the user explore Senpi's public strategy catalog with the Senpi connector. Use for "what
  strategies does Senpi have?", "recommend a strategy for a choppy market", "something low-risk",
  "what's in the catalog?", "show me templates", "details on Athena". An idea or a take the user
  wants to trade is senpi-strategy-author: build it with them, not from the catalog. Calls browse_strategy_catalog and get_catalog_strategy, with get_my_portfolio
  (the user's budget and holdings, when signed in) and get_asset_market_data (why now).
  Read-only catalog. A live ask ("deploy spider live with $50") is senpi-trade: a quoted
  strategy create after the user's yes, and no simulation offer. Trying a
  strategy as a simulation, on virtual money, is senpi-simulations.
  Also reads Senpi's Discover page, every user's public simulations with their settings and
  results: "what's working on Discover?", "top simulations this month", "show me that one's
  settings" (list_public_simulations, get_public_simulation).
---

# Strategy Discovery

Four tools; the last two are optional context:

- `browse_strategy_catalog` — the catalog as cards, one per variant family (a card's `variants` lists
  its siblings — offer those only through the parent), in neutral alphabetical order, or ranked
  for the user's `goal` (plain words, max 300 chars); optional `risk`
  (conservative/moderate/aggressive) and the constraints below. `limit` defaults to 8 — raise it when the user asks to see
  more or the whole catalog ("list everything" → `limit: 500`); `truncated: true` says more exist,
  `families` and `total_in_catalog` say how many. With `risk`, `assets`, `direction` or `exclude`,
  `matching` is how many fit them; `total_in_catalog` is still the whole catalog — never call the
  match "the catalog". A page holds only what fits in one response:
  for the whole catalog, call again with `offset` set to the page's `next_offset` until it comes
  back null, then present every family. Don't re-ask with different goals or risks to fill gaps.
  Before you say "all N", count the families you actually list: the count must equal `families`.
  If it doesn't (a page you didn't read, or entries you grouped away), list the missing ones or say
  plainly how many you're showing of how many — never claim the whole catalog over a shorter list.
- `get_catalog_strategy` — one entry in full by `strategy_id`: thesis, archetype, direction,
  leverage cap, minimum budget, declared risk level.
- `get_my_portfolio` — the signed-in user's balance and holdings (see below).
- `get_asset_market_data` — one coin's market read, for "why now" (see below).

## Turn the user's words into constraints

Pass what the user states as arguments, not as goal text. Leave out anything they did not say.

- Coins or markets they want to trade → `assets`: tickers as they name them (`SOL`, `DOGE`,
  `xyz:NVDA`) or a class word (`btc_eth`, `major_alts`, `universe_crypto`, `xyz_equities`,
  `commodities`, `fx`, `indices`, `pre_ipo`; "stocks", "gold" and "forex" map to one). A ticker no
  strategy trades widens once to its class when nothing else would be left: `widened` says so (name
  the class in words and say it is a broader fit, not an exact one). When the ticker was an `xyz:`
  one, `widened` lists several xyz classes: call it "other markets on Senpi's equities, commodities
  and FX venue" or "other xyz markets", plainly, never one class.
- "Long only", "long-only", "no shorting", "never short" → `direction` `long` **and** `exclude`
  `shorting`, in the first call: `direction: long` alone only drops the short-only strategies and
  keeps the many that trade both sides, which is not what "long only" asks for. "I want to go
  long on X" (a view, not a rule) → `direction` `long` alone. "I want to short" → `direction`
  `short`.
- "Not copy trading", "no crypto", "no stocks", "not DCA" → `exclude` with `copy_trading`,
  `crypto`, `equities`, `dca`.
- What they have to put in ("I have $500") → `budget_usd`. It never removes anything: a strategy
  whose minimum is above it carries a caveat, and you say so ("needs at least $X, below that it
  runs degraded").
- The mood, the market or the style ("choppy market", "low-risk", "intraday") stays in `goal`; a
  stated risk appetite also goes in `risk`.

Each card carries `caveats` (plain notes — say them, they are why a fit is not exact) and
`asset_match` (how many of the stated assets it covers; a higher one is the closer fit). If nothing
matched, `unmet` lists the constraints that left nothing: say which one to relax and offer the
search again without it, rather than a bare "nothing found". `warnings` names a ticker no strategy
declares: tell the user it is not covered by a fixed strategy.

## Budget and holdings (only when the user is signed in)

When the user's own account is in play ("what fits me", "with what I have", a budget not stated),
read `get_my_portfolio` once: their balance sets `budget_usd`, and the coins they already hold are a
reason to prefer a strategy that trades them, or one that does not pile onto the same book. Use the
balance the user named over the one read. If that read fails or they are not signed in, carry on
without a budget or holdings and say so once.

When the user is signed in and names a budget, still read `get_my_portfolio` once and compare:
if the amount they named is more than the idle cash in their main wallet, say so in one line
("you named $500; your main wallet holds about $16, so the rest would need depositing first").
Never treat the named amount as money they have.

## Why now

For the top three results, say why now, from the market. Each card lists up to four `assets`:
take up to two of those coins and read `get_asset_market_data` with `asset`, `intervals` `["4h"]`
and `candle_limit` `8`. Read three things and say them plainly: the 24-hour change, whether
funding is positive (longs pay) or negative (shorts pay), and the 4-hour trend. The trend needs at
least four closes: compare the last close with the close six candles before it (the seventh from
the end; the oldest one if fewer), give the change in percent, and say whether you read it as
up, down or flat for this asset: the same move is a trend on one asset and noise on another.
Say what that means for the strategy's style (a trend-follower likes a
clear trend; a fader likes a stretched one). A card with no assets trades the whole universe: say
that, and give no single-coin "why now" for it. Read each coin once across the cards: a coin
already read for an earlier card (BTC or ETH, say) is not read or described again. A coin that cannot be read is left out; never make
up a number. This is context for the choice, not a signal to act on.

## What this data is — and isn't

- Entries are **declared template metadata** (what the strategy does, its risk posture, its
  minimum budget). Tracked live performance is not in this result — never invent a return number,
  and say so if the user asks for one. How users' simulations of it have done is a separate read
  (What others are simulating).
- The catalog has a version (`catalog_version`, `catalog_updated`); quote it when the user asks
  how current the list is.
  The catalog is read live from senpi-skills and reread every 15 minutes: `catalog_as_of` is when
  it was last confirmed current, and `catalog_stale: true` means the last refresh failed and this
  is the last good copy — say so if the user is choosing on the latest entries.

## What others are simulating

Senpi's Discover page lists every user's simulations (Hypersims) under their username. Two more
tools read it. Both are read-only and start nothing.

- `list_public_simulations` answers "what's working on Discover?", "top simulations this month",
  "the worst ones", "the most forked" and "how have people's simulations of hawk done?".
  - `strategy` takes the catalog id. `asset` takes the exact symbol, in the case it is listed
    (`BTC`, `kPEPE`). An asset or strategy in the question goes in these filters: never pick rows
    out of an unfiltered page yourself.
  - `limit` is at most 25. A reply with `next_cursor` has more rows: call again with the same
    arguments plus `cursor`, until you hold the count asked for ("top 50" is two pages of 25). A
    cursor sent with other filters or sort is refused: list again without it.
  - `summary` covers every match, not the page. How many match is `total_count`;
    `summary.simulation_count` counts public simulations only. `summary.traded` is the sample the
    median and `positive_pct` cover. Never add `traded` and `never_traded` for a total.
  - Leave `direction` out for best first. `asc` is worst first, except with `max_drawdown`, where
    `desc` is.
  - `group_by` `strategy` gives one row per catalog strategy with its medians across users. A row
    with no strategy id is a single run that isn't from the catalog.
  - Its `platform` block holds Discover's Senpi-wide counts, private simulations included ("how
    many simulations are running on Senpi?"). When it is `null`, the counts couldn't be read
    right now: say so, and never fill them in.
- `get_public_simulation` opens one by the `id` on its row: the owner's username, every setting
  with its value, what it changes from its base, its results and the catalog strategy it came
  from.

What they never show: a strategy's code, or another user's wallet, positions and fills. A private
simulation is listed by its owner's username and results only. It has no id, so it can't be
opened: keep its place in the ranking and say it is private. A row marked as the user's own is
theirs: say so, and open it with their own simulation tools (senpi-simulations), which also read
their private ones.

Every figure here is simulated: a record, not a promise, and not a live track record. A run with
too few trades is too early to judge, and one user's return came from one market window: say so
rather than naming a winner. Usernames and simulation ids may be shown.

When the user wants to try what they found:

- **A forkable one runs a catalog strategy as it is** (its source names which). The user can test
  that setup here: the same catalog strategy with those settings as one variation beside the
  control, changing only the settings whose value differs from the catalog strategy's own
  (senpi-simulations quotes it, shows it and starts it on their yes). An exact copy is a fork,
  which is not in this plugin: they ask their Senpi agent to fork it, by its id.
- **One that is not forkable says why.** When it runs its owner's own code, there is nothing to
  copy: take what its settings and results say about the idea and build the user's own strategy
  with them (senpi-strategy-author).

## Presenting the result

- Write for the user, not about the tools. Never name a tool, argument or response field, never show
  a field as `key: value`, and never quote a raw code or enum value (snake_case labels, error codes,
  request ids): say in plain words what was read and what it found. A failed read is "couldn't be
  read right now", not its error. Wallet addresses, strategy ids and coin symbols may be shown.
- Two or three fits beat ten: name, one-line belief, risk level, minimum budget, and why it
  matches the user's goal.
- Then ask how they want to start, in one question: simulate it first, as Hypersims (Senpi's
  simulations), or go straight to real money? Recommend simulating first, and say why: a Hypersim
  runs the strategy on live Hyperliquid prices with virtual money, so they can run the pick as it
  is (the control) next to 5 to 12 variations of its settings, side by side, keep the best, and only
  then put money on that one (senpi-simulations). Their call. A user who already asked for live
  gets no question about simulating; the quote (senpi-trade) still needs their yes.
- Encourage the user to code their own strategy from their idea (senpi-strategy-author): a catalog
  strategy is a starting point, not the end.
- Always end with the honest boundary: starting a strategy with real money is a quoted strategy
  create (senpi-trade) that runs only after the user's explicit yes; deposits and withdrawals stay
  in the user's Senpi account at senpi.ai. A simulation tries it on virtual money
  (senpi-simulations). Never imply you deployed anything you didn't.
