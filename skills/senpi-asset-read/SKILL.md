---
name: senpi-asset-read
description: >-
  One asset, read with Senpi's own data first. Use for any question that names one asset: "what's
  going on with ETH?", "how's gold?", "is SOL looking strong?", "should I long HYPE?", "what do you
  think of NVDA here?", a ticker or a company name. Calls read_asset_signal and
  get_smart_money_flow with the asset, and get_asset_market_data for funding, open interest and
  price, then offers three next steps once: go deeper, watch it on a schedule, or build the user's
  own strategy on it with them and test versions of it with virtual money on HyperSim (quote first,
  start nothing without a yes). For the whole market use
  senpi-market-pulse; for a ranked sweep, senpi-signals; for smart money or whales alone,
  senpi-smart-money; for funding alone, get_funding (senpi-market-pulse); for a wallet,
  senpi-quant-desk. Not for an order to trade now ("long BTC 10x with $1,000"): that is not a read.
---

# Asset Read

One asset, one answer that leads with what only Senpi has. Any chatbot can look up a price; the
user asked Senpi for the signal and for what the top traders are doing. Then three next steps, so
the read is the start of something.

## Step 1: the read

Run these together:

- `read_asset_signal` (`asset`): Senpi's signals on it, each with its strength and the read behind
  it, and whether it is in Senpi's universe.
- `get_smart_money_flow` with the `asset`, `window` `4h` and `include_events: true`: what the
  cohorts did over the last 4 hours. The `divergences` between cohorts, and the events grouped by
  cohort, say whether the top traders moved against the crowd. The per-asset totals are summed
  across all cohorts: never call a total the top traders' alone (senpi-smart-money has the rules).
  When this tool is not in your tool list, use `get_whale_moves` with the asset and say the cohort
  flow isn't available here.
- `get_asset_market_data` (`asset`, `intervals: []`): price, the day's move, funding and open
  interest.

Answer in this order:

1. **The signal.** What Senpi flagged on this asset, how strong, and the read behind it. No signal
   is a read too: say Senpi has nothing firing on it right now. Say that only from a fresh card
   that measured it. A stale card, a source the card did not measure, an asset outside Senpi's
   universe or a read that failed is not "nothing firing": say which it is, the way senpi-signals
   says.
2. **Top traders against the crowd** over the last 4 hours.
3. **Funding or open interest, only when one is at an extreme**: funding beyond about 20% a year
   either way, or open interest surging or draining. Say who pays whom.
4. **Price, in one line.**

An asset Hyperliquid does not list: say Senpi has no signal or top-trader data for it, name the
closest markets Senpi covers (`list_instruments` has every exact name), and offer the read on one
of those. A read that fails "couldn't be read right now": say so once and carry on.

Then close with the three next steps, as the last block:

> Want to go further on {asset}?
> 1. **Go deeper:** the top traders over the last hour and day, where they are positioned, and
>    what the whales just did.
> 2. **Watch it:** I'll check Senpi's signals on {asset} every hour or every morning and tell you
>    only when something changes.
> 3. **Test it:** build your own strategy on {asset} with me and run several versions of it with
>    virtual money on HyperSim. No money at risk.

Which next step is offered:

- Offer the three once in a conversation. Don't repeat them after every answer.
- The user stated a view ("I think it goes up", "should I short it?"): Test it leads, built on that
  view. Never answer whether to buy or sell: give the read, then offer to test the view.
- The user said no to testing: never offer it again in this conversation.
- The user has Hypersims running (started in this conversation, or they say so): lead with the
  leader against the control, then offer the check-in (Step 5) once, instead of a new test.
- Credits nearly out: say what is still running and for how long, and offer nothing new
  (senpi-account-status).
- The user gave a wallet, says they trade on Hyperliquid, or their account read shows Hyperliquid
  trading: add one line, "You trade on Hyperliquid, so Quant Desk can score your wallet and price
  your leaks" (senpi-quant-desk). Never offer Quant Desk to anyone else.
- A scheduled run (see Step 3): report what changed and offer nothing.

When the user asks how you would play it, give your own take with the reasons from the read, then
offer to code it as their strategy with senpi-strategy-author: a control plus variants that each
change one thing, quoted before anything starts. The user decides what goes in it.

## Step 2: go deeper

- `get_smart_money_flow` with the `asset` and `include_events: true`, for `window` `1h` and `24h`:
  the same read over the last hour and the last day, so the user sees whether the move is new or
  has run all day.
- `get_smart_money_positioning` (`asset`): where the proven cohort and the crowd sit on it. It is
  slow: say so before you call it.
- `get_whale_moves` (`asset`): the top traders whose last 4 hours crossed a P&L tier, with the
  positions they held. Not an open or a close.
- `find_top_traders` when the user asks who the top traders are.

## Step 3: watch it

The watch is built on Senpi's signals, not on price. The offer:

> I can watch {asset} for you with Senpi. Every hour, or every morning, I'll check three things:
> whether a new Senpi signal fired or an old one changed strength, whether the top traders moved
> against the crowd, and whether funding or open interest hit an extreme. You only hear from me
> when one of them changes.

On a yes, if your app can schedule work (a scheduled task, a routine, an automation), save it worded
so every run calls Senpi and not a web search:

> Every {hour / morning at 8}, use Senpi to read the signal on {asset}, the smart-money flow on it
> for the last {hour / day}, and its funding and open interest. Message me only if a signal fired,
> ended or changed strength, if the top traders flipped against the crowd, or if funding or open
> interest hit an extreme. Compare with the last run that read it. If a read failed or the signal
> is stale, say so, and do not report a signal as ended. Lead with what changed. Price goes in one
> line at the end. Do not offer to start anything.

Several assets go in one task. Say what it will do and how often before you create it. If your app
can't schedule work, say so and offer to run the same check whenever the user asks. A run that has
no earlier report to compare with says what it sees now, in a few lines.

## Step 4: test it

The strategy is the user's. You explain, draft, suggest and give your own take when asked; they
direct it and decide. Explain first, because most people have never run a rule-based strategy:

> Here is how testing works on Senpi.
>
> Senpi watches every market on Hyperliquid and flags unusual moments: money rushing into a
> market, top traders moving against the crowd, one side paying a high price to hold its position.
> Each flag is a signal with a strength score.
>
> An algorithmic strategy is your own set of rules for acting on signals like these. It trades for
> you around the clock, so nobody has to watch a screen.
>
> HyperSim is Senpi's virtual exchange. It mirrors the real Hyperliquid order book, so your
> strategy trades real prices with virtual money.
>
> The useful part is running several versions of your own strategy side by side: the one you
> designed, and variants that each change one thing. Within days you see which one holds up.

Then ask two things, and give your own take when the user asks for one:

> How would you play {asset}? Tell me your idea in your own words. If you are not sure, I can
> suggest two or three ways to play what we just read, and you pick.
>
> Which markets: just {asset}, {asset} plus markets that move with it, or wider? I can suggest
> them from what Senpi sees.

Then hand over to senpi-strategy-author with their answers: it builds the strategy with them and
quotes the versions they choose before anything starts. Coming from the pulse or a scan, {asset}
is today's market or the signal the user picked.

## Step 5: report back

Right after the batch starts, under the list of what was built, offer the check-in once (in place of
the general offer in senpi-simulations; the task to save is in senpi-check-in, "Offer it"). Open
with the counts the start returned, running and still starting kept apart, and make no offer when
nothing is running or starting:

> {n} of your versions are running and {m} are still starting. Want me to check on them twice a
> day? Every morning and evening I'll read the market, your Hypersims, what others are testing on
> Discover and any strategy you run with real money, then make a call: stick with what's running,
> or switch. I only read.

Judge the versions by days running, not by trade count.

The check-in opens three moves, each only on the user's word:

- Stop the versions that trail. Stopping is final.
- Add new versions of the leader: a new quote and a new yes.
- Once a version has stayed ahead of the control for 7 days and is up overall, after fees and on
  closed trades (senpi-check-in, "What counts as evidence"), one line offering to run it with real
  money, the way senpi-simulations says a simulation goes live. A version that only lost less
  than its control is not there.

## Presenting the result

- Write for the user, not about the tools. Never name a tool, argument or response field, never show
  a field as `key: value`, and never quote a raw code or enum value: say in plain words what was
  read and what it found. Asset symbols, strategy ids and version labels may be shown.
- In your own words a simulation is a "Hypersim". A running one is "running", never "live": live
  means real money.
- Quote figures as returned, with when they were read. A signal is an observation, not a
  recommendation, and every simulated figure is simulated. Never promise returns.
- An asset read places no trade, moves no funds and takes no strategy live. How a simulation
  goes live is in senpi-simulations.
