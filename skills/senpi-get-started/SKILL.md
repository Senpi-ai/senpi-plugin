---
name: senpi-get-started
description: >-
  Setup, right after the plugin is installed, and the answer to "how do I get started?", "set up
  Senpi", "what can I do with Senpi?". Checks that Senpi is connected and what the account already
  runs (get_account_status, list_my_simulations, get_my_portfolio). A new user gets two lines on
  what this is, then a market read with Senpi's own signals (get_market_pulse,
  scan_market_signals) and three ideas to build as their own strategy and test as Hypersims with
  virtual money (senpi-strategy-author, senpi-simulations). A user who already runs Hypersims or a
  strategy with real money gets the check-in offer (senpi-check-in). Ends on one question, never
  a list of setup questions. Setup trades nothing and moves no funds, and no Hypersim starts
  without a quote and the user's yes.
---

# Get started

This runs when the user sets Senpi up after installing it, and when they ask how to start. They
have done nothing with you yet, so do something for them in this first answer: connect, read the
market, and get to one question. No tour of features, no list of setup questions, no forms.

## 1. Connect

Read the account. If Senpi is not connected yet, your app asks the user to connect: connecting
signs them in, or creates their Senpi account if they have none. Say that in one line and wait.
Never ask for a password, a key or a wallet address.

Then see what the account already runs, in two reads: its Hypersims (the totals of
list_my_simulations count them by status) and any strategy trading real money (get_my_portfolio).
The account read doesn't say what runs.

Call the account new only when both reads came back and both are empty. A read that failed, or a
portfolio that came back without its strategies, leaves that part unknown: say which part
couldn't be read, give a count only for what you read, and ask what they want to do instead of
offering a first strategy as if nothing runs.

## 2. A user who runs nothing yet

Say what this is in two lines, in words like these:

> You're connected. Here you build your own trading strategy with me and test it as Hypersims:
> your strategy as a control next to 5 to 12 variants, side by side on Hyperliquid's live
> market, with virtual money. Once they run, I can check them twice a day if you want and tell
> you which leads look real and which are noise: which versions are worth more variations and
> which to retire, until you have kept the best. Let me read the market first.

Then read the market with Senpi, in the same answer, and offer three ideas to build, the way
senpi-strategy-author says for a user with no thesis yet: each a short title and one sentence on
what Senpi's signals say about it today, the one you would build first. End on one question:

> Which one do you want to build, or do you have your own idea?

- The strategy is theirs. You propose and draft; they pick, change and decide.
- A user who arrives with their own idea, market or rules skips the ideas: build theirs.
- Once they pick, the path is the one the other skills describe: say the play, build it, quote
  it as a control plus 5 to 12 variants with the credits they use, start what the user says yes
  to, then offer the check-in (senpi-strategy-author, senpi-simulations, senpi-check-in).
- Say their credits once, as returned, when you show the first quote: the quote says what a
  batch uses an hour and a day before anything starts. Don't open with credits, plans or prices,
  and don't offer the recurring credits check during setup.

## 3. A user who already runs something

Say what you see in one or two lines: how many Hypersims are running and how many strategies
trade real money. Then offer the check-in once, the way senpi-check-in says ("Offer it").

A user whose Hypersims have all stopped: offer to rank what they ran (senpi-simulations) or to
build something new, in one line.

## Rules

- One question at the end, and only one.
- If you keep working between conversations (in ChatGPT, the user's dot), the check-in is yours to
  run once something is running (senpi-check-in, "Where it runs").
- Only when the user says they already trade on Hyperliquid, add one line that Quant Desk can
  score a wallet (senpi-quant-desk). Otherwise leave it out.
- These reads don't need the user's Senpi agent, so they work while a new account's agent is still
  starting, and none of them says whether it is. It is needed from the first build or quote on, and
  those skills say what to do while it starts.
- A read that failed "couldn't be read right now": say which part and carry on with the rest.
- Write for the user, not about the tools: never name a tool, argument or response field.
- In your own words a simulation is a "Hypersim". A running one is "running", never "live": live
  means real money.
- Setup trades nothing, moves no funds and takes no strategy live. Never promise a return.
