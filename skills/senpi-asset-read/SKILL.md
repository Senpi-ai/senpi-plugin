---
name: senpi-asset-read
description: >-
  A market read on one named asset, with Senpi's own data first. Not for the user's own position
  or strategy on that asset (senpi-portfolio), not for writing a strategy (senpi-strategy-author),
  not for funding alone (get_funding, senpi-market-pulse) and not for an order to trade now ("long
  BTC 10x with $1,000"). Use for "what's going on with ETH?", "is SOL looking strong?", "should I
  long HYPE?", "what do you think of NVDA here?", a ticker or a company name asked about as a
  market. Calls read_asset_signal and get_smart_money_flow with the asset, and
  get_asset_market_data for funding, open interest and price, then offers three next steps once: go
  deeper, watch it on a schedule, or build the user's own strategy on it with them and test
  versions of it with virtual money on HyperSim (quote first, start nothing without a yes). For the
  whole market use senpi-market-pulse; for a ranked sweep, senpi-signals; for smart money or whales
  alone, senpi-smart-money; for a wallet, senpi-quant-desk.
---

# Asset Read

One asset, one answer that leads with what only Senpi has. Any chatbot can look up a price; the
user asked Senpi for the signal and for what the top traders are doing. Then three next steps, so
the read is the start of something.

## Step 1: the read

Run these together:

- `read_asset_signal` (`asset`): Senpi's signals on it, each with its strength and the read behind
  it, and whether it is in Senpi's universe.
- `get_smart_money_flow` with the `asset`, a `window` and `include_events: true`: what the
  cohorts did over that window. Use `4h` unless the user's question names another horizon (`1h`
  for right now, `24h` for the day). It takes `latest`, `1h`, `4h` and `24h` and nothing else:
  for another horizon use the closest one and say which you used. The `divergences` between
  cohorts, and the events grouped by cohort, say whether the top traders moved against the
  crowd. The per-asset totals are summed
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
2. **Top traders against the crowd** over the window you read, named.
3. **Funding or open interest, only when one stands out for this asset.** What is ordinary on a
   small, volatile market can be an extreme on BTC. Senpi's own funding screen starts at 20% a
   year by default, which is a reference point only. When it matters, `get_funding` with the
   asset gives its last 7 days. Say who pays whom.
4. **Price, in one line.**

An asset the markets Senpi covers do not list: say Senpi has no signal or top-trader data for it.
A similarly spelled market is often a different asset: name one only as a question ("did you mean
{market}?") and never read it in the asked asset's place (`list_instruments` has every exact
name). A read that fails "couldn't be read right now": say so once and carry on.

Then close with the three next steps, as the last block:

> Want to go further on {asset}?
> 1. **Go deeper:** the top traders over the last hour and day, where they are positioned, and
>    what the whales just did.
> 2. **Watch it:** I'll check Senpi's signals on {asset} every hour or every morning and tell you
>    only when something changes.
> 3. **Test it:** build your own strategy on {asset} with me, run it side by side with 5 to 12
>    variants on HyperSim with virtual money and keep the best. No money at risk.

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

When the user asks how you would play it, give two or three ideas to test from the read, each
framed as a strategy to simulate with virtual money. Do not pick a side: these are ideas to test,
never an answer on whether to buy or sell. Then offer to code the one they pick as their strategy
with senpi-strategy-author: a control plus variants that each change one thing, quoted before
anything starts. The user decides what goes in it.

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
so every run calls Senpi and not a web search. A morning run names the user's time zone: ask once
if you don't know it.

> Every {hour / morning at 8, with the time zone}, use Senpi to read the signal on {asset}, the
> smart-money flow on it for the last {hour / day}, and its funding and open interest. Message me
> only if a signal fired, ended or changed strength, if the top traders flipped against the
> crowd, or if funding or open interest hit an extreme. Compare with the last run that read it.
> If a read failed or the signal is stale, say so, and do not report a signal as ended. Lead with
> what changed. Price goes in one line at the end. Do not offer to start anything.

Several assets go in one task. Say what it will do and how often before you create it. If your app
can't schedule work, say so and offer to run the same check whenever the user asks. A run that has
no earlier report to compare with says what it sees now, in a few lines.

## Step 4: test it

The strategy is the user's. You explain, draft and suggest ideas to test; they direct it and
decide. Explain first, because most people have never run a rule-based strategy:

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
> The useful part is running your own strategy side by side with its variants: the one you
> designed as the control, and 5 to 12 variants that each change one thing. Then you compare
> them on the same market, see which lead is real and which is noise, and keep the best.

Then ask two things:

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
> day? Every morning and evening I'll read the market, your Hypersims and what others are testing
> on Discover, then compare each version with its control and tell you which gaps are real and
> which are noise: which are worth more variations, which to keep running and which to retire. I
> only read.

Judge the versions the way senpi-check-in says ("How to judge"): with a test on the user's own
results, never by a fixed number of days or trades.

The check-in opens two moves, each only on the user's word:

- Retire the versions the evidence says to retire. Stopping is final.
- Add new variations of the leader: a new quote and a new yes.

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
