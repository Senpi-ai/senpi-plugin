---
name: senpi-trade
description: >-
  Act on the user's real Senpi account with the Senpi connector: "long BTC 5x with $100", "close
  half my ETH", "cancel that order", "move my stop to 61,000", "start hawk with $200", "copy
  0x…", "take my best simulation live with $500", "close that strategy", "top up my strategy
  with $50". Reads first with get_my_portfolio and get_my_orders. Every real-money call (trade,
  trade_close, ratchet_stop, strategy, strategy_close, wallet_move) needs a quote: call quote with
  the tool, action and exact args, show the user what it does, ask, end your turn. Only "yes",
  "go" or "place it" is a yes; "sounds good" or "your call" is not. After the yes, call the tool
  with the same args and the quote_id within 60 seconds; any change needs a new quote. Never
  deposits into or withdrawals out of Senpi (they stay in the app), never a crypto address, never a saved wallet, never
  without a yes.
---

# Trade

These tools move real money on the user's own Senpi strategy wallets. Simulations, on virtual
money, are senpi-simulations; this skill is for the real account only.

## Read first

- `get_my_portfolio`: the user's wallets, strategies and open positions. Every write names a
  `strategyWallet` from here: one of the user's Senpi strategy wallets, never a saved wallet.
- `get_my_orders`: resting orders (limit, take-profit, stop), each with its `orderId` and
  `strategyWallet`. `{"action":"open"}` reads them all; `{"action":"status","strategyWallet":"0x…","orderId":123}`
  reads one. Read-only.

When the user's ask leaves out the wallet, the size or the stop, ask; never guess a wallet.

## Every write: quote, show, ask, stop

1. Call `quote` with `tool`, `action` and `args`: the exact arguments the tool will be called with,
   without `quote_id`. `slippagePct` is 0.1 to 10, 3 when left out. On a strategy the user's Senpi
   agent runs, `trade` edit and `trade_close` close take only the default 3%: leave `slippagePct`
   out there.
2. Show the user what it does, in plain words: the asset, long or short, the margin and the
   leverage, the stop, the slippage, and the price and fees when the quote's `summary.pricing` has them.
   Say any `warning` the quote gives. Say when it has no stop (`has_stop` false). Write for the
   user: never name a tool, argument or field, and never show a quote id.
3. Ask whether to go ahead, and end your turn.
4. Only an explicit yes counts: "yes", "go", "place it". "Sounds good", "your call", "you pick"
   or "ok?" are not: ask again. A change ("make it $200", "3x instead") is not a yes: quote again
   and ask again.
5. After the yes, call the tool with the same args and the `quote_id` within 60 seconds of the
   quote: the 60 seconds are for this first call only. A quote is good for one call of exactly what
   it quoted. Expired, or anything changed: a new quote, shown and asked again.

## The tools

- `trade` open: `{"action":"open","strategyWallet":"0x…","asset":"BTC","side":"long","sizeUsd":100,"leverage":5,"stopLoss":{"percentage":20}}`.
  `sizeUsd` is the margin in USD. Every new position gets a stop: set `stopLoss` (a price or a
  percentage of margin); `takeProfit` is optional. A builder-dex asset is written `xyz:NVDA`.
- `trade` edit: `{"action":"edit","strategyWallet":"0x…","asset":"BTC","leverage":3}`; `sizeUsd`
  is the margin to hold. On a strategy the user's Senpi agent runs, change the stop with
  `ratchet_stop`, not here.
- `trade_close` close: `{"action":"close","strategyWallet":"0x…","asset":"BTC","sizePct":50}`, all
  of it when `sizePct` is left out. The strategy keeps running.
- `trade_close` cancel: `{"action":"cancel","strategyWallet":"0x…","orderId":123}`, the `orderId`
  from `get_my_orders`. Cancelling a stop order leaves the position unprotected: say so before
  you ask.
- `ratchet_stop` set, edit or remove: `{"action":"set","strategyWallet":"0x…","asset":"BTC","floorPrice":61000}`.
  `floorPrice` is the trigger price. `tiers`: on an agent-run strategy `[{triggerPct, lockHwPct}]`
  (set needs `floorPrice`); on others `[{triggerRoe, lockRoe}]` (set needs `tiers`, edit changes
  tiers only). remove leaves the position unprotected and cancels its stop order; on an agent-run
  strategy it cancels every stop order on that side. Say so before you ask.
- `strategy` create: `{"action":"create","catalogStrategyId":"hawk","budget":200}`. `budget` is
  USD from the funding wallet.
- `strategy` copy_trader: `{"action":"copy_trader","traderAddress":"0x…","budget":200}`, with
  `mirrorMultiplier`, `slippagePct`, `stopLossPercentage`, `takeProfitPercentage` and `name` if
  the user sets them.
- `strategy` take_live: `{"action":"take_live","fromSimulationId":"simulation-…","budget":200}`, a
  simulation the user ran. Code the user uploaded needs their one-time approval in the Senpi app
  first; you can't give it. Say so when the call is refused for it.
- `strategy` update: `{"action":"update","strategyWallet":"0x…","settings":{"leverage":3}}`. An
  agent-run strategy takes its own keys; others take `mirrorMultiplier`, `slippage`,
  `stopLossPercentage`, `takeProfitPercentage`. A new `name` or `description` alone needs no
  quote, but still ask. Prefer update to closing and re-creating: a closed strategy's wallet does
  not come back to the pool.
- `strategy_close`: `close_positions` closes every open position and keeps the strategy running;
  `close` stops it and returns its funds to the funding wallet. `{"action":"close","strategyWallet":"0x…"}`.
  Say which one the user gets.
- `wallet_move`: `top_up` moves `amount` USD from the funding wallet into a strategy, `withdraw`
  moves it back to the funding wallet: `{"action":"top_up","strategyWallet":"0x…","amount":50}`.
  `status` with `topUpRequestId` reads a top-up and needs no quote. Money only moves between the
  user's own Senpi wallets.

## When a call is refused

- Tell the user what the tool's message says, in plain words, and do what it says. Don't soften it
  and don't add to it.
- Never quote again and retry on your own: ask the user first.
- Follow what the reply tells you to do next, whatever its first words:
  - It says to send the same call again with the same quote_id (the agent could not confirm, was
    asleep or starting, or another deploy was running): send exactly the same call with the same
    `quote_id`, within 10 minutes, waiting first if it says to. It finishes the call or reads its
    outcome and never runs twice. Never a new quote for it. Reading the account as well is fine.
  - It says don't repeat the call, or to read the account before anything else: read
    `get_my_portfolio` and `get_my_orders`, tell the user what they show, and send nothing again.
- An empty wallet pool, a lapsed plan or no credits: the user fixes it in the Senpi app; don't
  retry before they do.

## Never

- Deposits, withdrawals to an outside wallet, credits or a plan: those stay in the Senpi app.
- Give, repeat or accept a crypto address to send funds to.
- Trade a saved wallet or any wallet outside the user's Senpi strategy wallets.
- Act without the user's explicit yes to the quote you showed.
- Suggest a trade, a size or a leverage the user didn't ask for. Every answer is information, not
  financial advice.
