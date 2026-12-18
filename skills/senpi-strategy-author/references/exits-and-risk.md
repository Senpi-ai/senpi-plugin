# Exits and risk

## Units first

`max_loss_pct`, `retrace_threshold`, `trigger_pct`, `lock_hw_pct` and `weak_peak_cut.min_value` are
**ROE %**: percent of the margin, not of the price. The price move is the ROE divided by the
leverage.

| ROE | at 3x | at 5x | at 10x |
|---|---|---|---|
| 6% | 2.0% of price | 1.2% | 0.6% |
| 8% | 2.7% | 1.6% | 0.8% |
| 20% | 6.7% | 4% | 2% |

Always say a stop to the user in price terms at the strategy's leverage. A stop that is a small
price move sits inside normal noise and stops winners out before they run. Lower the leverage
before you tighten the stop.

## Pick a preset by horizon

Start from one preset's `dsl_preset` block in [dsl-presets.yaml](dsl-presets.yaml), copied into
`exit.dsl_preset`, then fit its numbers to the strategy (next section).

| Preset | For | Stop from entry | First lock | Time cuts |
|---|---|---|---|---|
| `let_winners_run` | trend, breakout, momentum, following traders | 8% ROE | at +20%, keeps 25% of the best | none |
| `balanced` (default) | general, unsure | 8% ROE | at +10%, keeps 30% | flat-and-fading cut at 6h; outer bound 72h |
| `mean_reversion` | fading spikes, range trades | 6% ROE | at +5%, keeps 30% | flat-and-fading cut at 2h; outer bound 48h |
| `scalp` | fast in and out | 5% ROE | at +5%, keeps 50% | flat-since-entry cut at 45m; outer bound 90m |
| `parabolic_runner` | an identified parabolic move only | 18% ROE | at +30%, keeps 30% | outer bound 14 days |

Time cuts belong to the horizon, not to the preset:

| Meant to be out in | `weak_peak_cut` | timed closes |
|---|---|---|
| minutes to an hour | yes | short; the cut defines the hold |
| within the day | yes, 60 minutes or more | 60 minutes or more |
| days | no | nothing under 48 hours |
| weeks | no | nothing under 5 days |

`balanced` carries a 6-hour cut. For a strategy that holds for days, take `let_winners_run` or turn
the cuts off. Keep `weak_peak_cut.min_value` below the first tier's `trigger_pct`, or the cut can
close a trade that already locked profit.

## Fit the numbers to the trade

A preset's numbers are ROE, so their size in price changes with the leverage, and the same price
move is ordinary on one asset and rare on another. Work out three things before you keep a number:

1. **The move the entry bets on:** how far, and in how long. A fade of a 3% spike bets on a point or
   two back within hours; a trend entry bets on several percent over days. The scanner's own
   thresholds and lookbacks say which.
2. **The asset's normal move in that time.** `get_asset_market_data` gives daily candles for 90
   days: take the usual high-to-low range of a day, for each asset the strategy trades. A hold of
   several days sees more than one day's range.
3. **Each exit number as a price move:** ROE ÷ leverage.

Then, in price terms:

- **The stop from entry sits outside the normal move** for the time the trade lasts. Inside it,
  ordinary movement closes the trade before the idea plays out.
- **Say what a hit stop costs:** about `marginPct × max_loss_pct ÷ 100` percent of the free
  balance, so 20% margin with an 18% stop is 3.6%. With adds on, quote it on the margin after every
  add: the open plus `max_adds_per_position` adds, at most `max_asset_margin_pct` of account value
  ([position-scaling.md](position-scaling.md)). So 10% margin, two adds at `addMarginMultiple: 1` and
  an 18% stop is about 5.4%. If that is too much, lower the margin, or lower the leverage and
  `max_loss_pct` together so the price distance stays. Do not pull the stop back inside the normal
  move.
- **The first lock sits at a gain the bet should reach in its time.** Further out, nothing ever
  locks: the stop and the time cut decide every trade and the ladder does nothing.
- **A time cut matches how long the bet takes.** An idea that needs weeks, cut at 48 hours, is a
  two-day trade.
- **The ladder keeps its shape:** rising triggers, locks that never shrink, no lock of 0.

Example: stocks whose usual day is about 3% of price, at 3x, on an idea that plays out in two
days. `let_winners_run` unchanged puts the stop 2.7% of price from entry, inside one usual day, and
the first lock at a 6.7% move, which few two-day trades make. If the idea needs 4.5% of room, that
is `max_loss_pct: 13.5`; a first lock after a 3% gain is `trigger_pct: 9`.

Move only the numbers that do not fit, usually `max_loss_pct` and the first triggers, and leave
the rest of the preset as it is. Tell the user every number you moved and why.

## How the exit works

- **Stop from entry.** `max_loss_pct` closes the trade when it has lost that much ROE.
- **Locks.** Once the trade's ROE reaches a tier's `trigger_pct`, the stop moves to
  `best ROE so far × lock_hw_pct / 100`. The highest tier reached applies. Below the first trigger
  nothing is locked.
- **The stop follows the best price**, not the current one. It only moves up for a long and down for
  a short, except for the one step back at the first lock when the early trail is on (below), and
  an add before the first lock: it moves the stop to `max_loss_pct` from the new average entry,
  which is lower for a long that averages down. Nothing is sold on the way up; a lock only sets where a reversal closes the trade.
- **Every exit is a full close.** Only a scanner signal with `intent: "reduce"` takes part of a
  position off ([position-scaling.md](position-scaling.md)).
- **The locks are the trailing stop.** From the first trigger on, the stop trails the best price.
  A user who asks for a trailing stop is asking for this; no preset needs its early trail turned
  on for it.
- **The early trail is a second one, off in every preset.** With `phase1.enabled: true` the stop
  follows `retrace_threshold` ROE behind the best price from the moment the trade opens, until the
  first lock.
  - It replaces the stop from entry whenever it is the tighter of the two. With a
    `retrace_threshold` below `max_loss_pct` that is from the first minute, and `max_loss_pct`
    never applies.
  - A trade that rises a little and falls back closes at a loss: up 6% ROE and back, with a retrace
    of 10, closes near -4%.
  - It ends at the first lock; from there only the locks set the stop. If the trail stood higher
    than the first lock's floor, the stop steps back: with a retrace of 10 and a first tier of
    `{trigger_pct: 20, lock_hw_pct: 25}` it is about +10% just before +20% and +5% just after. A
    first lock that keeps at least `100 × (1 - retrace ÷ trigger) + retrace ÷ leverage` percent
    does not step back.
  - While it is off, `retrace_threshold` and `consecutive_breaches_required` do nothing. Left out,
    `enabled` means on: always write it.

Say it to the user in plain words before you name a preset:

> Your stop moves up as the price moves your way (down for a short). As the trade gains it follows
> behind and locks in more of the gain. It never sells while the trade is still going your way.

With `allow_add` on, add: "An add before the first lock resets the stop from the new average price,
so buying more lower moves the stop lower (higher for a short)."

Then the ladder as outcomes, starting where the trade is now. For `let_winners_run` at 5x:

> - Below +20% ROE nothing is locked yet; the stop is 8% ROE below entry, a 1.6% price move.
> - At +20% your stop moves to +5%. From there the trade can't lose money.
> - At +50% your stop moves to +30%.
> - At +100% your stop moves to +85%.

Add a line for each time cut the chosen preset has.

If the user says "take profit at X", that is a take profit, not a lock: set `exit.take_profit_roe_pct`
(below). With one set, add: *"When a position's gain on your margin (ROE) reaches your target, the
whole position is sold, unless the stop closes it first. This covers every position of the strategy,
including ones already open."* A `takeProfitRoePct` the scanner sends on a signal covers only the
position that signal opens; say so.

### Check the ladder before you build it

Offer a concrete alternative, never just a warning:

- **First lock further than the asset usually moves in the trade's time** (as a price move at the
  leverage): most trades never reach it, so nothing is ever locked. Lower the trigger, or offer a
  preset that locks sooner.
- **`lock_hw_pct: 0`:** exits flat and still pays fees. Never ship one.
- **A lock that keeps less than the fees:** a tier's floor is `trigger_pct × lock_hw_pct ÷ 100`
  ROE, and the round trip's fees are their percent of the position × the leverage in ROE. A floor
  under that closes a "locked" trade at a loss. Raise the trigger or the lock.
- **Locks that shrink as triggers rise:** almost always a typo. Read it back.
- **Preset against the idea:** a fader on `let_winners_run`, a multi-day trend on `scalp`.

If the user keeps their choice after you explain it, build what they asked for.

## A stop from the scanner does not bind

The only stop a position has is the preset's. A `stop_price` in the signal's `data` is recorded and
ignored. To express a structural stop, convert it to ROE at the leverage and set `max_loss_pct`:

```
LONG:  max_loss_pct = (1 - stop_price / entry_price) × leverage × 100
SHORT: max_loss_pct = (stop_price / entry_price - 1) × leverage × 100
```

The preset is one value for the whole strategy. A stop that changes per trade cannot be expressed;
size the preset to the widest stop the idea tolerates and tell the user.

## Take profit (`exit.take_profit_roe_pct`, signal `takeProfitRoePct`)

Only if the user wants one.

- **Where:** `exit.take_profit_roe_pct: <number>`, under `exit:` beside `dsl_preset`, never inside it,
  is the strategy default. A signal's top-level `takeProfitRoePct` overrides it for the position that
  signal opens ([scanner-contract.md](scanner-contract.md)). A later position on the same coin, or a
  flip to the other direction, gets the yaml value or its own signal's value.
- **Unit:** ROE %, the same unit as `trigger_pct`. A number from 0.1 to 1000, inclusive; any other yaml
  value is refused. The scanner rejects a signal with any other value before it is sent, as a scanner
  error: nothing opens, and the yaml value is not used instead.
- **What it does:** closes the whole position. The runtime places it after the open fills, checks
  every ~30 s, and places it again when it is missing, short of the size or off its price. The yaml
  value covers every position of the strategy: positions already open, adopted ones, and resting
  entries once they fill. If the price is already past the target, the runtime closes the position at
  market.
- **Short limit:** a short whose target price would be at or below 0 (take profit at or above
  100 × leverage, for example 300 or more at 3x) gets no take profit.
- **Tiers:** a take profit at or below the first tier's trigger in ROE (`trigger_pct`, or `trigger_r`
  × 1R) closes before the ratchet starts, so no tier engages; tell the user.
- **Adding it to a running strategy:** a position already past its target closes at market within
  about 30 s, and a take profit set by hand or by `strategy_update` on that coin is replaced.
  **Removing it:** the runtime stops placing new take profits and cancels nothing. Existing take-profit
  orders stay and can still fill; a position with its own signal value keeps its take profit. To drop
  one, cancel it with `edit_position` (`takeProfit.percentage: 0`). Tell the user before either.
- **Simulations:** the take profit works the same.
- **Close reason:** `take_profit` marks only the runtime's own market close. When the take-profit order
  fills on the exchange, the runtime's record reads `manual_close`, or `closed_externally`.
- **Not `takeProfitPercentage`.** Both are ROE, but `strategy_update` `takeProfitPercentage` is a
  separate setting of the trading engine. On a runtime strategy use the runtime key.

## Risk limits (`risk.guard_rails`)

They are checked before every new entry and every add to a held position. Closes are never
blocked. A package with an entry action and
no `guard_rails` block is refused.

| Limit | What it does | When it resets |
|---|---|---|
| `daily_loss_limit_pct` | stops new entries after the day's loss passes this percent | 00:00 UTC; stays stopped until then even if the day recovers |
| `drawdown_halt_pct` | stops new entries after a drawdown from the profit peak passes this percent | never by itself, unless `drawdown_reset_on_day_rollover: true` (then at 00:00 UTC) |
| `max_consecutive_losses` + `cooldown_seconds` | after that many losing trades in a row, pauses entries for the cooldown. Needs both fields | after the cooldown |
| `per_asset_cooldown_seconds` | no new entry on an asset closed less than this long ago | when the time passes |
| `max_entries_per_day` | at most this many entries per UTC day; each add to a held position counts as one | 00:00 UTC |
| `bypass_max_entries_per_day_on_profit` | lets entries past the cap while the day is in profit | |

`max_entries_per_day` is a ceiling, not a pace: the whole allowance can fire minutes after 00:00 UTC.
If a risk reading fails, entries pause; there is no permissive fallback.

A sensible start, to tune to the style:

```yaml
risk:
  data_retention_seconds: 259200
  guard_rails:
    daily_loss_limit_pct: 15
    drawdown_halt_pct: 25
    drawdown_reset_on_day_rollover: false
    max_consecutive_losses: 3
    cooldown_seconds: 3600
    per_asset_cooldown_seconds: 14400
    max_entries_per_day: 5
    bypass_max_entries_per_day_on_profit: false
```

Faders and fast strategies want a shorter `per_asset_cooldown_seconds` and more entries a day;
strategies that hold for days want the opposite.

## Sizing

- The signal's `marginPct` is a percent of the free balance in (0, 100]. `strategy.margin_pct` is the
  fallback in the same unit. `0.2` means 0.2%, not 20%.
- `slots` caps how many positions are open at once.
- In a simulation, `budget_usd` is the simulated balance the strategy starts with. Very small
  margins can fall under the exchange's minimum order and open nothing.
