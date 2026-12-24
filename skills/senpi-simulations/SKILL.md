---
name: senpi-simulations
description: >-
  A live ask ("take my simulation live", "put $300 in X") is senpi-trade: a quoted take_live
  after the user's yes, no simulation offered; for uploaded code that yes also approves the code. Runs, ranks, stops, resumes and explains the user's
  simulations ("is it paper trading?"). Packages and ideas go to senpi-strategy-author first. "Best"
  is your read of return, Sharpe, drawdown and profit factor: list_my_simulations sort "return". Say
  "running", never "live". Never start a batch without a yes to it: quote_simulations with its exact
  arguments, show every variant and the credits an hour and a day, ask, end your turn. "Simulate",
  "yes", "go" or a tapped budget is a yes; "your call", "you pick", "sounds good" are not: recommend
  simulating, ask again. A change ("$500 each", "swap it in") is not a yes: requote and ask. Call
  create_simulations only after a yes to the latest quote, with its arguments and quote_id.
  "Just noise?": rerun beside the control's copies.
---

# Simulations

A simulation runs one strategy on the user's own Senpi agent with simulated dollars: it reads the
same markets and takes the same signals as the live strategy would, and no real money moves. Each
running simulation uses Senpi credits every hour. A **group** holds the variations of one strategy;
a **variant** is one simulation in it, with its own settings.

No AI decides a trade once a simulation runs: the strategy's code does, on the same live prices
for every variant. That makes it a test: a control (the strategy as it is) next to variations that
each change one setting, started together on the same budget, then ranked. The loop is the same
every time: run a control and its variants, compare them, keep the best, then test new variations
of the leader (senpi-check-in keeps it moving). Unless the user asked for live, encourage
simulating several variations before real money: it shows which settings earn their place
before any money is at risk.

One batch holds at most 20 simulations, or 19 variations of a running simulation (it counts as the
20th); a larger batch is refused. Split a larger ask into batches, each quoted
and started on its own yes. Past that, two limits decide how many run:

- **Credits.** A simulation starts only while the user's credits cover the next hour of everything
  already running plus the new ones. When credits run out, every simulation pauses, with no grace
  period. They resume by themselves once credits are added (a top-up, an upgrade or the renewal),
  oldest first, as far as the new credits cover. Live strategies keep trading on an active plan. An
  agent with no money on it, or with no plan, pauses too, and comes back by itself once the user
  adds credits or subscribes.
- **The agent's box.** Simulations run on the user's Senpi agent. Its size follows what the account
  pays for, not how many simulations are asked for: every account gets a starting size, and a
  plan, bought credits or auto top-up raise it, usually within a minute or two. What doesn't fit
  doesn't start, and the answer says why.

**Short on credits: credits first, stopping second.** When the user's credits won't cover what
they run or ask for, or they ask how to make them last, say first what keeps every simulation
running: adding credits, or turning on auto top-up, both in their own Senpi account. Offer to stop
some only after that, as the second choice. Running out only pauses a simulation, and it picks up
again once credits arrive; a stop is final and ends that test for good. Give no link, and no
top-up price or size.

## How it works, when the user asks

- **Asked if it is paper trading, say yes: paper trading modernized for the AI era.** Paper
  trading tested one idea at a time. Here an AI agent codes the strategy and runs many versions
  of it at once, all day, on Hyperliquid's live market with virtual money. Then give the details
  below.
- **The strategy's real code, on the real runtime.** The same code and the same runtime as a live
  strategy, on the user's own Senpi agent.
- **Only the exchange is simulated.** Its orders go to Senpi's simulated exchange, not to
  Hyperliquid, from a wallet with a virtual balance that can't send or receive funds.
- **The market is real.** Hyperliquid's live mainnet prices, order book and funding: not the
  testnet, and not a replay of the past.
- **Fills are modeled.** Each order is priced against the top 20 levels of the live order book; a
  market order is a limit 3% from the mid, with no random slippage added. Hyperliquid's base fees
  and hourly funding are charged, and stops are checked every 3 seconds. Left out: queue position,
  market impact and latency, so live fills can differ.
- **What it costs.** A simulation uses Senpi credits every hour it runs, on virtual money: the
  user's own funds are never touched. Running a strategy live costs $0.00: no credits, however
  long it runs, so the credits pay for the test and running the winner live adds none. It trades
  the user's own funds. On a paid plan Senpi charges no trading fee; without one, its trades pay
  the Senpi fee that senpi-account-status reports. Hyperliquid's own exchange fees apply either
  way. What a lapsed plan pauses is covered in senpi-account-status.
- **Never guess past this**, and never say you can't tell how it runs. Give the page that answers
  the question:
  [what it is](https://senpi.ai/resources/learn/ai-trading-simulations-on-hyperliquid),
  [how it works](https://senpi.ai/resources/learn/how-hypersim-works),
  [how orders fill](https://senpi.ai/resources/learn/how-simulated-orders-fill-on-senpi),
  [testing many versions](https://senpi.ai/resources/learn/test-strategy-versions-in-hypersim),
  [taking one live](https://senpi.ai/resources/learn/take-a-hypersim-simulation-live).
- **Then give them a way in.** A user who asks what this is or how it works ("what's HyperSim?",
  "how does this work?") usually has nothing to test yet. After the answer, name two or three
  ideas they could test: from Senpi's starter ideas (`list_strategy_ideas`, where your tools have
  it; leave out any whose moment has passed) or from what the market is doing. Offer to read the
  market and build one with them, or their own idea (senpi-strategy-author).

## Run a batch

1. **The strategy.** A catalog id from `browse_strategy_catalog` (for example `hawk`), or one of the
   user's running simulations as `from_simulation_id`: its variations join its group.
2. **How many.** Exactly the number the user asked for. When they named no number, recommend a
   control (the strategy as it is) plus 5 to 12 variants. Where in that range is your call, by
   how much the strategy leaves open: say the number you recommend and why. Many versions side
   by side is the test: run them, compare them, keep the best. Show what the batch uses in
   credits an hour and a day, from the quote, and let the user decide how many to run: every
   version added uses credits and makes the comparison stricter for all of them
   (senpi-check-in corrects for how many are compared).
   Start only the ones they say yes to. Never add a variant they did not say yes to, a base
   included: when they ask for 3, the batch has 3.
3. **The variants.** Vary what the user asked about. When they named no setting, pick what tests
   the strategy, one change per variant: its scoring (the entry score), a scanner threshold, its
   entry management (cooldown, size, leverage, never above the catalog's `leverage_max`) or its exit
   management (stop, trailing, profit lock; never a timed close or weak-peak cut the strategy does
   not already use). Keep each far enough from the strategy's own value to show a difference, and
   say in plain words what it tests ("pickier entries: score 7 instead of 5"). Each variant is a
   `settings` map applied over the strategy's own, with a short `label` that says what it changes
   (`lev3`, `score7`). When the user wants to see what is noise ("test these and show me what's
   just luck"), add identical copies of the control as rows after it: empty `settings`, labelled
   `<control>-copy-2`, `<control>-copy-3` (Find the winners says what a copy is). They are quoted
   and started with the control and the variations, on the same yes and budget. A copy never
   starts without its control in the same batch.
4. **Setting keys.** Use only keys you have read for this strategy. For a catalog strategy, read
   `get_catalog_strategy` before you show the batch: its `settings` lists every key a variant can
   change, with the strategy's own value. Show each variant's exact values, and after the yes start
   the whole batch in one `create_simulations`. A running simulation's `settings`
   (`get_my_simulation`) or a group's `settings_diff` (`list_my_simulations`) work too. Never guess
   a key. Only when `get_catalog_strategy` answers `settings_unavailable` and the user has no
   simulation of the strategy: make the first of the count the strategy as it is (empty
   `settings`), start that one alone after the yes, read its settings once it has an id, then
   start the rest with `from_simulation_id`. If a change you showed has no key, say so instead of
   picking another.
5. **`budget_usd`.** One budget for the whole batch, so the variants compare: the user's figure,
   else $1,000 (pass `budget_usd: 1000`: left out, a `from_simulation_id` batch starts with that
   simulation's budget). Above the maximum, the refusal names it. Hyperliquid refuses an order under $10,
   and a strategy's order shrinks with its leverage, so a variant at lower leverage can order under
   $10 and never trade. Each variant needs `min_budget` × `leverage_max` ÷ its leverage, rounded up
   to a whole dollar (hawk: $15 × 5 ÷ 3 = $25 for a 3x variant). When the budget is lower than
   that, say which variants may never trade and the budget they need.
6. **`idempotency_key`.** A new key for each batch the user asks for. Reuse a key only to retry the
   same batch or to check its progress: the same key never starts a variant twice.
7. **The group.** Leave `group_name` out unless the user names a group: the batch then joins the
   strategy's own group (`hawk`), which is the name the user will use to find or stop it later.

### Show the batch, then start it on a yes

Before any `create_simulations`, call `quote_simulations` with the exact `strategy` (or
`from_simulation_id` or `package_id`), `variants`, `budget_usd` and `group_name` you will start. It
answers a `quote_id`. Show the user every variant of the count, in one message:

- each variant: its label and what it changes from the strategy as it is (or "the strategy as it
  is"), and the budget each starts with;
- the cost an hour and a day, the credits they have now and how long those last;
- that a strategy which waits for a breakout, like hawk, can go hours without a trade;
- for a package of their own, the first time you show it: that they can read the code before
  it starts (senpi-strategy-author, Showing the code). An ask to see the code is not a yes: show
  every file, then ask the same question again.

For one simulation the cost quote reads: "${Name} ${what it does}. ${quoted budget} of virtual money, ${n}
credits an hour. Start it?" For a batch, list each variant with its budget, then the total and the
credits an hour and a day, and end with "Start it?". Just above the question, on its own line, say
what live costs to run: "Cost: $0.00 to run live."

Then ask whether to start exactly this, and end your turn. When you proposed these as a test of a
new strategy (the user didn't ask to simulate), ask one question instead: "simulate these first, or
take it live as it is now?" Live is a quoted take_live after the user's yes (senpi-trade): of the
simulation, or of their uploaded package itself when they want no simulation. For code the user
uploaded, that yes also approves the code (Taking a simulation live). A "simulate" answer is the yes. Start nothing until the user says yes. "Simulate", "yes", "go" or a budget they tapped
is the yes; "your call", "you pick" or "sounds good" is not: recommend simulating and ask again. On
the yes, call `create_simulations` with the same arguments and that `quote_id`.

Offer budget choices only after quoting each one, with its credits an hour on every choice. After
the user turns simulating down, don't offer it again in this conversation.

A message that changes the batch is a change, not a yes, even when it reads as an order: "deploy
them with $500 each", "swap it in for the current one", "replace the old one with the improved
one", "drop its leverage and start it". Quote the new batch, show it, ask, and end your turn. Only
a yes after the new quote starts it. The yes covers this batch only: the next batch is quoted and
shown again, while calling again with the same key to check progress or retry needs no new yes.

When `create_simulations` refuses for a missing or changed quote, do what the refusal says: quote
again, show, ask. Never start the batch another way.

### Relay the answer as given

`create_simulations` answers once the agent has accepted the batch. Its `message` is written for
the user: relay it as is, with its numbers, and don't round, soften or drop any part of it. It says
how many started of how many asked, which ones did not start and why, what the simulations now use
an hour, and how long the credits last. End that answer with one offer, once in a conversation,
only when something is running or starting and not when the user already has one: the check-in
(senpi-check-in, "Offer it"). "Want me to check on these twice a day? Every morning and evening
I'll read the market, your Hypersims and what others are testing on Discover, then compare each
version with its control and tell you which gaps are real and which are noise: which are
worth more variations, which to keep running and which to retire." When the user asked for
results at a time they named ("after an hour", "tomorrow morning"), offer that one check in
its place ("Watch them"), never both. On a yes, save it the way that
skill
says: it only reads, and it never starts, stops or changes anything. The check-in reads the user's
credits on every run, so offer the
recurring credits check (senpi-account-status, "Keep watch on the user's credits") only when the
user said no to the check-in, never in the same message, unless one is already set up or the user
said no to it in this conversation.

- **Show what was built.** The message lists every simulation that is running or starting, with
  its budget and the settings it was sent with. Show that part as a numbered list, one line each,
  under "Here's what I just built on your dedicated Senpi agent:", and keep every label, budget
  and setting as given (`simulations` carries the same as `budget_usd` and `settings`). For a
  package you wrote, add one line on what its code does. A call with a key that was already sent
  lists no settings: read each one's `settings_diff` from `list_my_simulations` instead.
- **A partial answer is the normal answer at a limit.** `not_started` lists each variant that did
  not start with its reason and a detail: `insufficient_credits` (the credits don't cover the next
  hour), `invalid` (a setting the strategy doesn't have, or a repeated label: its detail says
  which), `failed`, or one of three about the agent's box:
  - `BOX_UPGRADE`: it doesn't fit, and the account hasn't paid for a larger agent. One comes with
    bought credits, auto top-up or a plan, all in the user's Senpi account, usually within a
    minute or two. Stopping a simulation or starting fewer makes room without it.
  - `BOX_MEMORY`: the agent is being made larger right now, or its size couldn't be read (the
    detail says which). They can be tried again in a couple of minutes.
  - `BOX_FULL`: the agent is at its largest size. Room comes only from stopping other simulations.

  Say which ones and why, in plain words: where the `message` names one of these in capitals, say
  what it means instead. Never start them again on your own: once there is room or credits, they
  go in a new batch with a new key, quoted and shown first. Credits are added in the Senpi app. An
  `invalid` variant can be fixed and started the same way.
- **They start one after another.** A started variant's id is empty until its deploy creates it.
  Call `create_simulations` again with the same `idempotency_key` to read each one's progress and
  id; nothing new starts.
- **The agent is waking** (`waking`): nothing was created yet. Say so, and call again with the same
  key and `quote_id` after the time it gives.
- **The agent is starting** (`provisioning`): nothing was created yet. Say so. Once it runs, quote
  the batch again, show it, ask, and on the yes start it with the new `quote_id` and a new key.
- **Refused**: relay the reason as given (no plan, plan lapsed, out of credits, and the like). Plans
  and credits are handled in the user's Senpi account; give no link.

## Watch them

- `list_my_simulations {group_id}` follows one batch; with no filter it lists every simulation,
  and `totals` counts them by status with the credits a day they use.
- `get_my_simulation {id, include: [positions, closed]}` is one simulation in full: its open
  positions (entry and mark, size, leverage, margin, liquidation price, unrealized P&L, funding
  since open, fees so far) and its closed ones (entry and exit, realized P&L, fees, funding, why it
  closed). Funding paid is negative.
- You can't wait in this conversation, but a schedule can. When the user asks for results "after an
  hour" or "every morning", start the batch (after its yes), say when the results start to mean
  something, and offer once to check at the times they asked for (senpi-check-in). A single
  time asked for is a single check: schedule one run where the app can, and never turn it into
  a recurring check-in without asking. Where the app can't schedule it, or the user says no,
  rank when they ask again.

## Trade inside a simulation

- `simulation_trade` opens or changes a position in one of the user's simulations (`simulation`:
  its id or wallet): `{"action":"open","simulation":"simulation-…","asset":"BTC","side":"long","sizeUsd":100,"leverage":5,"stopLoss":{"percentage":20},"idempotency_key":"<a new key you make for this change>"}`;
  edit changes `sizeUsd`, `leverage`, `stopLoss` or `takeProfit`. `simulation_trade_close` closes
  a position (`sizePct`, all of it when left out) or cancels an order (`orderId`).
- Virtual money, no quote: the user's own ask is enough. Never trade a simulation on your own
  initiative or suggest a trade. They act on simulations only; a real strategy wallet is refused.
- Make a new `idempotency_key` for each change (letters, digits, `.`, `_`, `:` or `-`, up to 128)
  and send it on the first call. An unclear answer or no answer: call again with that same key,
  never a new one, before any other change to that position.

## Find the winners

- "Best", "winning" and "the winners" are your read, not one column. List the versions sorted by
  return, so the order is the same every time, and show each one's return, Sharpe, max drawdown,
  profit factor and trades. Then say which you judge best and why: the highest return is not
  always the best strategy. When the user names a measure, such as Sharpe, drawdown or win
  rate, sort by that one and rank by it. Always pass the sort: with none, the connector ranks
  by Sharpe.
- Across strategies: `list_my_simulations {group_by: strategy, sort: return}` returns one row per
  group with its best variant by return and how many variants matched.
- Inside one group: `list_my_simulations {group_id, sort: return}`. Other sorts: `sharpe`,
  `max_drawdown` (smallest first), `win_rate`, `profit_factor`, `trades`, `credits_per_day`.
- Say what your pick changes from the group's base (`settings_diff`), with its return, Sharpe,
  max drawdown, profit factor and trade count. Simulations Senpi marks as having too few trades
  to rank come last; `min_trades` leaves them out. Say how many trades each rests on: what a
  handful of trades can show is your judgment, and the user should hear the count.
- A ranking is a record of simulated results, not advice and not a promise of live returns.
- A list says who is ahead, not whether the lead is real: say that a pick made from the list is
  ahead on the figures and has not been tested against its control. When the user asks which
  version is really better, test it the way senpi-check-in says ("How to judge"): against its
  control, on everything each did while both ran, paired by day, with a confidence interval
  and a significance level computed in code.
- When the user asks whether a result is just timing or noise, offer a rerun beside identical
  copies of the control, in one new batch quoted like any other:
  - `from_simulation_id` is the original control's simulation id: the run started as the
    strategy as it is in that experiment, never the variant they asked about. Find it by its id
    from that batch, or by a label that says so (as-is, standard, control). When labels are
    generic or reused (`v1`, `v2`), ask which run was the control. Never pick it by
    `settings_diff`, `is_base` or sort order: the group's base can be a variation.
  - Leave `budget_usd` out, so every row starts with the control's budget. When you show the
    batch, say each budget is the control's.
  - The variants are the candidate again and at least two identical copies (empty `settings`,
    `<control>-copy-2`, `<control>-copy-3`). The candidate's `settings` are each key whose value
    in its full settings differs from the control's (`get_my_simulation` on both). Never use its
    `settings_diff`: it is measured from the group's base, which can be a variation. Never send
    the unchanged keys either: one can be refused, such as `strategy.default_leverage` on a
    strategy whose scanner sets each signal's leverage. Label it `<its label>-rerun`.
  - Labels have 40 characters at most. A candidate label over 34 characters cannot take
    `-rerun`: label it `rerun`. A copy always carries the control's full label, never a
    shortened one, since a copy with any other prefix is not counted. A control label over 33
    characters cannot take `-copy-<n>`, and a running control cannot be renamed: say before
    quoting that `copy_spread` cannot pair copies of it, label them `copy-2`, `copy-3`, and after
    they run compare the rerun with them yourself, by the ids the batch returned.
  - They start together, so they trade the same market window. A result from another time traded
    another market: never set the old run's return against the new copies.
  - When the quote refuses the control (stopped, or its package can't be read), say what would
    differ before you offer anything else, such as copies of the catalog strategy with its own
    settings.

  A copy of control X is a variant labelled `<X>-copy-<n>` with X's settings and budget, started
  with what it measures: the spread counts only rows labelled so, never a row just because its
  `settings_diff` is empty. The copies run the same code and settings, so their spread is
  run-to-run noise from entry timing and fills, an estimate from a few runs. Rank them only once
  the rerun and at least two copies of this batch are running (a row that failed or stopped
  leaves the batch short), and only from this batch. Then say where the rerun's return sits
  against that spread, inside it or outside and by how much: what that shows is your read, and
  with two or three copies the spread is a rough measure.

<!-- shared:copy-spread -->
**Ranking them:** `list_my_simulations {group_id}`'s `copy_spread` counts the running control and tagged copies of one batch (stopped runs are left out: their return froze), read from every simulation in the group whatever the call filters on. Quote its note beside the ranking, including what it left out, and compare with it only the variations in its `same_window_labels`: one inside the spread is no winner. Use it for a rerun only when its `batch_id` is the batch that rerun started in: another batch traded another market. With `copy_spread_unavailable` instead, say the spread could not be read and rank without it. A list without `group_id` carries no spread: read the group for it.
<!-- /shared:copy-spread -->

## Stop the losers

- `stop_simulations {ids}` (up to 200) or `stop_simulations {group_id}` (every queued, running or
  paused simulation of the group). Stopping is final: a stopped simulation keeps its record but
  never runs again. Stop what the user named. When they ask to stop "the losers", list the ones you
  would stop and why, and stop them once they agree.
- Relay what was stopped, what could not be stopped and why, and the credits a day saved. Stopping
  something already stopped is not an error.
- `resume_simulation {id}` is for a paused simulation (paused when credits ran out, for example).
  It is admitted like a new one. A refusal for credits means credits are added in the Senpi app.

## Taking a simulation live

Going live is real money, through senpi-trade. When the user wants to run a simulation with real
money ("take my best simulation live with $500"), find it ("best" is `list_my_simulations` with
sort "return"), then quote `strategy` take_live with that simulation and the budget, show the user
what it does, ask, and end your turn. Call it only after an explicit yes, with the same args and the
`quote_id`.

If the simulation runs code written outside Senpi, the quote has a warning: the yes approves that
exact version of the code, and which websites it may reach. Show the user the warning in full with
the quote, and ask for one yes to both. Only their own message is that yes; never approve it for
them. A change to the code or its settings needs a new quote and a new yes. If the quote is
refused `CODE_NOT_APPROVED`, tell the user what its message says. Never say it can't go live.

Say what it costs to run, in these words: "Cost: $0.00 to run live." It uses no credits. On a paid
plan Senpi charges no trading fee; without one, its trades pay the Senpi fee that
senpi-account-status reports. Hyperliquid's own exchange fees apply either way.

Deposits and withdrawals happen only in the user's Senpi account. Placing trades, funding a
strategy and moving money between their Senpi wallets are senpi-trade: quoted, then only on a yes.

## Presenting the result

- In your own words to the user, the product is a "Hypersim" (plural "Hypersims"). Tool names,
  arguments, ids and a connector `message` relayed as given keep their words.
- Write for the user, not about the tools. Never name a tool, argument or response field, and never
  quote a raw code or enum value: say "your agent's box is full", not `BOX_FULL`. The one exception
  is the `message` of a create, which is already written for the user. Simulation ids, group names,
  variant labels and coin symbols may be shown.
- Quote figures as returned, with when they were read. A source named in `sources_unavailable`
  "couldn't be read right now"; never fill it in.
- Every figure is simulated: never call simulated P&L money the user made.
- A simulation that is running is "running", never "live": "live" means a strategy trading real
  money.
