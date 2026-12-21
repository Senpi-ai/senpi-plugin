---
name: senpi-account-status
description: >-
  The user's own standing across Senpi, with the Senpi connector. Use for "how many points do I
  have?", "what's my rank?", "what are my fees?", "my referral rewards", "what plan am I on?",
  "how many credits do I have left?", and what running out of credits or a lapsed plan stops
  ("what happens if I run out of credits?", "do my strategies stop?"). Calls get_account_status
  (the user's own account). A question about which plans Senpi has or what one costs is answered
  with a link to senpi.ai/pricing, never a list. Read-only. Also use when the user has said no to
  the check-in (senpi-check-in) after connecting Senpi or starting simulations: offer to set up a
  recurring credits check with get_account_status that tells the user when credits.status is low
  or out. Any Senpi tool reply with a notice: tell the user what it says.
---

# Senpi Account Status

One tool, `get_account_status`: the user's own standing. Returns: current plan with renewal date,
Senpi credits (remaining, granted and used this cycle, burn per hour and hours left), points
(total, base/perp split, multiplier, rank and rank change), the Senpi trading fee, unclaimed
referral earnings, and account basics.

## Keep watch on the user's credits

Senpi can't reach the user through you: it only hears from you when you call a tool. So you watch
the credits for them, and you tell them.

- **Set up the check once.** The first time the user connects Senpi or starts a simulation with you,
  offer a recurring credits check and set it up on a yes, but not during setup (senpi-get-started):
  it comes after the check-in answer. Right after a batch starts, the check-in is the one offer
  (senpi-check-in), and it reads the credits on every run: offer this credits check only when the
  user said no to the check-in. If your app can schedule work (a
  scheduled task, a routine, a cron job, an automation, a loop), schedule one every 4 hours,
  or as often as the user asks, that calls `get_account_status` and tells the user only when
  `credits.status` is `low` (under `credits.low_below`) or `out`. Say what it will do and how
  often before you create it. If your app can't schedule work, call `get_account_status` at the
  start of each conversation about Senpi instead, and say that is what you will do. If the user
  says no, don't offer it again in this conversation.
- **A check costs no Senpi credits.** It reads the account and starts nothing. It runs on your
  own model.
- **Low**: say how many credits are left and that when they run out, simulations and the user's
  Senpi agent pause until credits are added. **Out**: say they are paused now. Either way, give
  the fix first: adding credits, or turning on auto top-up if it isn't on already, in their own
  Senpi account (no link, price or size), then the rule under "Short on credits" below.
- **Notices on tool replies.** Any Senpi tool reply can carry a `notice` (credits low, credits out,
  or simulations paused for credits). Tell the user what it says, in plain words, once per
  conversation, even when they asked about something else.

**Plans and prices are not listed here.** This connector has no plan catalog. When the user asks
which plans exist, what one costs or what a plan includes, say that Senpi's plans are shown at
senpi.ai/pricing and give that link. Never list plans, never quote a price or a credit size from
memory or from this file, and never suggest an upgrade. The user's own plan is theirs to hear:
quote it as their account status returns it, Starter included (a plan closed to new subscribers
that people already on it keep).

## Presenting the data

- Write for the user, not about the tools. Never name a tool, argument or response field, never show
  a field as `key: value`, and never quote a raw code or enum value (snake_case labels, error codes,
  request ids): say in plain words what was read and what it found. A failed read is "couldn't be
  read right now", not its error. Wallet addresses, strategy ids and coin symbols may be shown.
- Lead with what they asked; don't dump every section for a single question.
- **Fee**: quote `fee.percent` (and `fee.bps`, in basis points: 5 bps = 0.05%) exactly as
  returned — `0` means a paid plan pays no Senpi trading fee (Hyperliquid's own exchange fees
  still apply). A fee with `unknown_reason` means the fee couldn't be confirmed (the plan
  couldn't be read alongside it): say so, never that they pay nothing. Never state a rate the
  data didn't return.
- **Credits** are counted in credits, never dollars: never put a `$` on them or turn them into a
  money amount. Report `credits.remaining` as returned, with `granted` and `used` for the cycle
  and `cycle_end` when they help — the live balance is readable here, so give the figure rather
  than sending the user to the app. `by_category` splits the cycle's use between simulations and
  AI chat. `burn_per_hour` and `hours_left` are the account's own burn rate and runway: quote them
  as returned when the user asks how long their credits last. Whether credits are low is
  `credits.status`, never your own call: do not compute your own "low credits" percentages or
  projections — top-ups make simple ratios misleading. A field that came back empty is unknown,
  not zero. Credit top-ups exist; they are handled in the user's own Senpi account, never through
  this connector. Give no link to a payment page, and never quote a top-up price or size from
  memory.
- **Referral**: `unclaimed_usdc > 0` is claimable — in the Senpi app, not here. Referrals pay 15%
  of a referred friend's monthly Senpi spend for their first 12 months.
- A source named in `sources_unavailable` is unknown, not zero — say so rather than reporting
  empty values.

## Rules with no API behind them (policy, quote as-is)

- **Tiers carry no benefit right now**: no fee change, nothing unlocked. Don't bring tiers up,
  never suggest reaching or keeping one; if asked, say tiers carry no benefit right now. Points
  still accrue at the plan multiplier and still set leaderboard rank.
- **Out of credits on an active plan stops AI chat and simulations, not live strategies**: they
  keep trading. An agent with no money on it (no open position and no wallet holding more than
  $10) is paused within the hour, and comes back by itself when credits are added. A top-up or an
  upgrade brings chat back now, otherwise the renewal does, and the paused simulations resume by
  themselves as far as the new credits cover. With no plan, running out of bought credits is a
  lapse: the next rule applies.
- **Short on credits: adding credits comes before stopping anything**: when the account's own
  figures show credits running short (the hours left, a start refused for credits), or the user
  asks how to make them last, say first what keeps everything running: adding credits, or turning
  on auto top-up, both in their own Senpi account. Offer to stop simulations only after that, as
  the second choice: running out only pauses them until credits arrive, while a stopped simulation
  never runs again. Naming a top-up is not suggesting a plan upgrade, and it still takes no link,
  price or size.
- **A lapsed plan pauses everything**: when a trial or plan expires or a renewal fails, the agent
  and every strategy on it pause — no scans, no new entries, no stop moves. Open positions stay
  open; a stop already resting on the exchange still triggers; funds stay withdrawable. Once the
  account is paid up the agent comes back by itself and starts its strategies again, with nothing
  to unpause or recreate, unless the lapse ran long enough that the agent was deleted (the user
  then starts with a new agent). Never tell a user a subscription is not needed.
- **What spends credits**: simulations, by the hour while they run, wherever they were started
  (here or in the Senpi app); and AI chat, which is the user's own Senpi agent's AI use: every
  chat turn with it, in the Senpi app or through the Senpi Agent connector (`ask_agent`) when the
  user has added that one, and every subagent or background task it starts. There long threads
  cost more because the whole conversation is re-sent each turn, and a scheduled check-in (a
  recurring monitor of a strategy, say) is a full turn every time it fires.
- **Talking to you spends no Senpi credits**: you think on your own model, and this connector's
  tools use no Senpi credits, except the simulations they start. Credits shown as used on AI chat
  were spent by the user's Senpi agent, never by this conversation, unless you asked that agent
  through the Senpi Agent connector. Say so in the same answer whenever you give the AI chat
  figure or the split, without waiting to be asked: a user who reads that figure here will
  otherwise take it for what this conversation cost. Never call that usage odd or guess at a
  metering fault, and never advise against adding credits because of it.
- **A live strategy spends no credits**: its runtime ticks without a model call. That is not the
  same as needing no plan — the strategy runs on the agent, and a lapsed plan pauses both.
- **Chat with the Senpi agent is not free**: every turn there spends credits. Never tell the user
  it is free.
- **Credits are not money**: they can't be traded, withdrawn or deposited into a strategy. A
  shrinking meter is usage (simulations, and chat with the Senpi agent), never a trading loss.
- **Billing is a 30-day rolling cycle** from the user's own start date, never a calendar month.
  The plan's own credits land in full at the start of the cycle and expire at its end (no rollover).
  Purchased top-ups are separate: each keeps its own expiry and is not cleared at renewal.
- **Every plan includes every model.** Plans differ on credits and points rate, never on model
  access, so a cheaper plan never locks anyone out of the better model.
- **Upgrading is instant**, any day: the new plan's credits land immediately and the cycle restarts.
  **Downgrading or cancelling takes effect at the next renewal**, never mid-cycle, with benefits kept
  until then. There are no refunds for the unused part of a cycle.
- **The free trial lasts 14 days** from when the user deploys their agent, and is one-time. Never
  quote a credit figure for the trial: the starting amount has changed more than once, and the
  user's subscription page is the only source. When it ends, the agent and its
  strategies pause, but open positions are **not** auto-closed and funds are untouched.
- **Plan prices and credit sizes are not read here**: never quote one from memory or this file.
  senpi.ai/pricing shows them.
- **Payment happens in the user's own Senpi account, on the web**, never here. Give no link to a
  payment or checkout page: senpi.ai/pricing, which only describes the plans, is the one link to
  give.
- Changing, upgrading or cancelling a plan, and claiming referral rewards, happen in the user's
  own Senpi account — never through this connector.
