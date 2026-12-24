---
name: senpi-strategy-author
description: >-
  Write the user's own Senpi strategy as a package, upload it to their Senpi agent and run it as
  simulations: "write me a strategy that fades funding spikes", "help me create a strategy", "fix
  my strategy, it failed", an X take or an idea to trade. Build it with the user, a catalog
  template only when they ask. Then propose it as written plus 5 to 12 variants, one change
  each, as simulations (senpi-simulations quotes them), with each one's credits an
  hour, the total, the budget and how often it trades, and ask once: start them? If they never
  asked to simulate: simulate first, or live? Only "simulate", "yes", "go" or a tapped choice starts them; "sounds
  good", "your call", "you pick" and "ok" are not: recommend simulating and ask again. After a no,
  never offer a simulation again in this conversation. Simulations use virtual money and Senpi
  credits. Live: senpi-trade; the user's yes to the quote approves the code. It takes
  minutes: first send a five-step plan, then one line as each step ends.
---

# Write a strategy package

## Keep the user posted

Check the connection first: call `get_account_status`. If the Senpi tools are missing or the call
asks for a sign-in, say so in one line, help the user connect, and wait. Don't write the strategy
until Senpi is connected: without it the strategy can't be checked or simulated. On any other error,
try once more, say so in one line and go on. This one check comes before the plan below; skip it when
a Senpi tool has already answered in this conversation.

Building a strategy takes minutes, and the user sees nothing while you read, write and wait. Text
you send is the only sign of progress.

- First, before any reference file or tool call, send the plan in a few short lines (a task
  list where the client shows one), unless the user has no thesis yet (see When to use it):
  1. Check the markets it trades.
  2. Write the strategy.
  3. Put it on your Senpi agent.
  4. Test it on live data (about a minute).
  5. Start the simulation.
- Then, as each step ends, send its line before your next tool call. Never start a step while the
  last one has no line. One plain line each, for example:
  1. "HYPE trades on Hyperliquid; funding is -8.8% a year right now."
  2. "Wrote the strategy: long HYPE when funding turns negative above its 4-hour average."
  3. "It's on your agent. Testing it on live data now, about a minute."
  4. "It passed the live test."
  5. "The simulation is starting."
  Mark the task done where the client shows a list.
- Say nothing while you wait on the live test; step 3's line already said it is running.
- If a step fails and you fix it, say so in one line: what failed and what you changed.

A strategy is a small package of files: a manifest, one runtime file and a Python scanner. You
write the files, upload them to the user's own Senpi agent, fix what the upload reports, prove
the scanner runs, and then start simulations of it. The runtime on the agent owns everything
operational: it calls the scanner on a timer, sizes each trade, places it, and runs the exit.
Your code only reads data and says what it would trade.

This skill does not pick a catalog strategy for the user (senpi-strategy-discover does) and does
not run simulations of catalog strategies (senpi-simulations does). It never takes uploaded code
live without the user's yes to that exact version (see Going live).

## When to use it

- The user describes a trading idea and wants it built and tested.
- The user wants changes to a package they or you wrote earlier.
- A simulation of an uploaded package trades nothing, or fails, and needs a fix.

When the user has no thesis yet ("help me create a strategy", "not sure where to start", "any
ideas?"), don't open with questions or a list of assets to pick from. Read the market first
(senpi-market-pulse, senpi-signals) and, in place of those skills' closing offers, offer three
ideas to build, each a short title and one sentence on what the market says about it today. A new
user reacts to a story more easily than to a blank page, and learns nothing from a list of tickers.

- Put first the one you would build, with one more sentence on why.
- At least one is your own, from what you just read.
- The others can come from Senpi's starter ideas (`list_strategy_ideas`, where your tools have it).
  That list is static: its answer says when it was written and how to bring it up to date. Do that
  before you use one, and leave out any idea the market has nothing to say about today.
- An idea is a thesis, not a play: which assets express it, long, short or both, and every setting
  are worked out after the pick, from the market.

Then ask one question: which one, or do they have their own? When they pick, say the play (its
thesis, what the scanner reads, how a setup is scored, the entry and the exit) and start the plan
above. A picked idea gets the same build as any thesis: it makes the first step easy for the user,
never the strategy smaller.

When they have a thesis, a market or rules of their own, skip the ideas: they came to build theirs.
Ask only what is missing of: what it trades, what signal it acts on, long, short or both, and how
risky it may be. Then build.

## Read only what the step needs

Do not read every reference file up front. Each one you read stays in the conversation and slows
every later step.

- Before you write: [references/examples.md](references/examples.md) (copy the example closest
  to the idea), [references/scanner-tools.md](references/scanner-tools.md) (only the tools you
  call), [references/dsl-presets.yaml](references/dsl-presets.yaml) and
  [references/exits-and-risk.md](references/exits-and-risk.md): the exit is fitted to the
  strategy, not copied.
- Open [references/runtime-yaml.md](references/runtime-yaml.md) or
  [references/scanner-contract.md](references/scanner-contract.md) only for a field or rule the
  example does not show.
- Open [references/findings.md](references/findings.md) only when an upload or a validation
  returns a finding.
- Write each file once and keep it. Do not repeat the whole package in your messages to the user,
  unless they ask to see it (Showing the code).

## The package: flat, one instance

```
strategy.yaml          # id, version, a short catalog block, network.hosts if it calls an API
runtime.yaml           # the runtime file: scanners, entry action, exit, risk
scanners/scan.py       # def scan(inputs, ctx) -> list[dict]
scanners/scoring.py    # optional: pure math, no reads
```

- Exactly one `runtime.yaml`, at the root. No `instances:` list, no instance folders.
- `strategy.yaml` `id`: lowercase letters, digits and hyphens, at most 24 characters. It is the
  strategy id the upload answers with.
- `runtime.yaml`: `name: <id>-main`, `group: <id>`, and `strategy.wallet: "${<ID>_WALLET}"`: the
  id in capitals, hyphens as underscores, as the whole value. A lowercase or partial
  placeholder is refused.
- A strategy that calls an outside API lists every host it calls in `strategy.yaml`, under
  `network: {hosts: [api.example.com]}`. See "Outside APIs" below.
- Write a plain-words `description` in `runtime.yaml`: what it trades, the signal, when it enters
  and how it exits. The user sees it later.
- Paths are relative, no folder or file name starts with a dot, and only `.py`, `.yaml`, `.yml`,
  `.json`, `.md` and `.txt` files. No `__init__.py` in `scanners/`.
- At most 40 files, 128 KB per file and 512 KB in all.

Details and every rule: [references/package-layout.md](references/package-layout.md). Every
`runtime.yaml` field with its unit: [references/runtime-yaml.md](references/runtime-yaml.md).
Two whole packages to copy from: [references/examples.md](references/examples.md).

## The scanner contract

`scan(inputs, ctx)` runs on the user's agent, not in this conversation.

- It is called once per tick. It reads, scores and returns a list of signals. No loops, no
  sleep, no threads, no file writes.
- `inputs` is the scanner's `inputs:` map from `runtime.yaml`. Put every tunable there.
- Read Senpi data with `ctx.senpi_mcp.call_tool(name, args)`. There is no `ctx.call_tool`. An
  outside API is read only as "Outside APIs" below says.
- Remember things between ticks with `ctx.state` (`last()`, `recent(n)`, `append(dict)`). Set
  `state_history_max_count` above 0 or `append` raises.
- The package folder is read-only in a simulation, and the strategy id changes with each
  simulation and redeploy. Keep memory in `ctx.state`, never in a file in the package folder, and
  read positions for `ctx.wallet`, never for a strategy id written into the code. Spell every
  `inputs` key exactly as `runtime.yaml` does: code that reads `require_x` when the yaml says
  `requireX` gets nothing.
- A gate that returns early (outside a session, during warm-up) must still read when
  `ctx.dry_run` is true. A tick that reads nothing cannot be proven.
- Each signal is `{"asset", "direction": "LONG"|"SHORT", "marginPct", "leverage", "data"}`.
  `marginPct` is a percent of the free balance in (0, 100]: 10 means 10%. `marginPct` and
  `leverage` go at the top level, never inside `data`.
- Adding to or reducing a held position is a signal too: `intent: "add"`, or `intent: "reduce"`
  with `reducePct`, turned on under `risk.position_scaling`. Keys and rules:
  [references/position-scaling.md](references/position-scaling.md).
- Every key in `data` must be declared in `signal_data_schema`, and every declared key is
  required unless it says `required: false`. Put the score in `data`.
- A stop computed in the scanner does nothing. The only stop is the exit preset in
  `runtime.yaml`.
- On any error, return `[]`. Guard every response with `isinstance(resp, dict)` before `.get`.

Full contract and a skeleton: [references/scanner-contract.md](references/scanner-contract.md).

## Outside APIs

When the idea needs data Senpi does not have (a price index, a sentiment feed), the scanner may
read an outside API over HTTPS with `urllib.request`.

- Declare every host it calls in `strategy.yaml`:
  ```yaml
  network:
    hosts:
      - api.coingecko.com
  ```
- Each entry is one exact hostname in lower case: no `https://`, port, path, `*` or IP address.
  Validation fails on any other entry and names it.
- Declare every host the scanner calls, over HTTPS on port 443. Simulations do not block an
  undeclared host yet, so a missing entry won't show as an error.
- Only read from it. Pass a `timeout` of a few seconds: the call counts against the tick's
  `timeout_seconds`. On any error, carry on without it or return `[]`.
- Still read market data through `ctx.senpi_mcp`: a tick that reads nothing through it cannot
  be proven. The import of `urllib` gives a `W_VALIDATE_NON_MCP_SOURCE` warning; with the host
  declared, it is expected.
- Never put an API key or other secret in the package.

## Scanner tools are the agent's tools, not yours

The scanner calls the Senpi tools that run on the user's agent: `market_get_asset_data`,
`market_list_instruments`, `leaderboard_get_markets`, `discovery_get_top_traders` and others.
Their names, arguments and answers differ from the tools you have in this conversation. Use only
the tools, arguments and response keys listed in
[references/scanner-tools.md](references/scanner-tools.md). Never write a tool name, argument or
key from memory: a wrong one runs cleanly and trades nothing.

Check every ticker the package names with `list_instruments` before you write it. Use the exact
name it returns (`xyz:SP500`, not `SP500`).

## Exits and risk

Fit the exit to this strategy's leverage and assets: a preset copied unread is a guess.

- Every exit number is ROE (percent of margin). The price move is the ROE divided by the
  leverage: at 3x, a lock at +20% is a 6.7% price move and an 8% stop is 2.7%.
- Say the move the entry bets on, how far and in how long, and read how far each asset normally
  moves in that time (`get_asset_market_data`, daily candles).
- Start from the preset in [references/dsl-presets.yaml](references/dsl-presets.yaml) closest to
  the idea. Then move the numbers that do not fit, usually the stop and the first triggers, until,
  as price moves at the strategy's leverage, the stop sits outside the normal move and the first
  lock sits at a gain the bet should reach in its time. A first lock the asset rarely reaches
  locks nothing: the stop and the clock decide every trade. Tell the user every number you moved.
- The locks are the trailing stop: from the first one on, the stop follows the best price. The
  early trail (`phase1.enabled`) is a second one, off in every preset, and it ends at the first
  lock.
- [references/exits-and-risk.md](references/exits-and-risk.md) says what each part does, how one
  hands over to the next and how to fit the numbers. Read it before you write the exit or
  describe it to the user.
- Add a `risk.guard_rails` block: a package without one is refused.

## The loop

Before uploading a package the user did not write with you, tell them this plainly. Once uploaded,
its code runs on their agent when it is validated and when it runs as a simulation, with no further
question. It can read their Senpi account (balances, positions, profile) and send data to the hosts
it declares in `network.hosts`. It cannot trade or move funds. Upload only code they wrote or
trust. Going live needs their yes to that exact version.

1. **Write** the package.
2. **Upload** every file with `upload_strategy_package {files: [{path, content}]}`. Always send
   the whole package, not just the file you changed.
   - `stored: true`: keep the `package_id` and the `settings` map. Read the warnings.
   - `stored: false`: nothing was kept. Each finding has `code`, `file`, `line`, `what`, `why`
     and `fix`. Apply the fix and upload again.
   - A refusal whose message starts with `[E_PACKAGE_...]`: fix the files as it says.
   - The agent is waking or starting: send the same files again after the time it gives.
3. **Stop rule.** If the same finding code comes back after two attempts to fix it, stop editing.
   Tell the user what is blocking, in the finding's own `what` and `fix` words, and let them
   decide.
4. **Validate** with `validate_strategy_package {package_id}`. The first call starts one live
   tick and answers `status: running`. Call again with the same `package_id` until `status` is
   `done`. `interrupted` means call again: a new run starts.
   - `PASS`: the code loads, a real tick ran, it read live data, and its signals would be
     accepted. Only PASS means it runs.
   - `UNPROVEN` is not a pass. The tick read nothing. Usually a gate that ignores `ctx.dry_run`.
   - `FAIL`: fix each finding, upload again (a new `package_id`), validate the new id.
   - A PASS with a "no signals emitted" warning on a new scanner: check every key the code reads
     against [references/scanner-tools.md](references/scanner-tools.md).
   - Another validation is running on the agent: wait and call again.
   The same stop rule applies.
5. **Simulate** with `create_simulations {package_id, variants, budget_usd, idempotency_key,
   quote_id}`, only after senpi-simulations' quote, show, ask and the user's yes to that exact
   batch. Unless they named a count, recommend the package as written (the control) plus 5 to
   12 variants (senpi-simulations, "How many"), how many depending on how much the design left
   open, each one change to it (scoring, a
   scanner threshold, entry or exit management, adds to a held position), said in plain words
   with what it tests. A
   variation has to change what the strategy does: a setting that is switched off, such as
   `retrace_threshold` while the early trail is off, tests nothing. Variations can come from the
   strategy's own open choices and, where it helps, from what others are testing on Discover
   (`list_public_simulations` by asset or strategy, shown as senpi-strategy-discover says; open a
   run with `get_public_simulation` before you take a setting from it), and the
   user chooses. Put the
   quote's rate on every line and the
   total under them, e.g. "2. Deeper dips only: buys an 8% dip instead of 5% · $1,000 · 10 credits an
   hour" … "All 8: 80 credits an hour (1,920 a day)", plus how often it should trade and, the
   first time,
   that they can read the code before it starts (Showing the code). Under the total, on its own
   line, say what live costs to run: "Cost: $0.00 to run live." Close with one question. A user
   who asked for simulations (a test, variations, a Hypersim) has chosen them: ask only "Start
   it?", as senpi-simulations does. Only when the test is your idea and they said neither simulate
   nor live, ask "simulate these first, or take it live as it is now?" instead. After a no, never
   offer a simulation again in this conversation, not even "if you change your mind".
   Each variant's `settings` may use only keys from the `settings` map the upload returned, with
   values of the same type. A variant with empty `settings` runs the package as written.
   `budget_usd` is the user's figure, else $1,000 of virtual money (leave it out); don't ask first. Leave `group_name` out: the
   batch joins the package's own group. Then follow senpi-simulations: relay its `message` as
   given, and watch and rank the same way.

Uploads and validations are limited per hour. Fix with thought, not by retrying.

Finding codes and what to do about each: [references/findings.md](references/findings.md).

A PASS proves the strategy runs, not that its logic is right. Read your own math against a known
case before you call it done.

## Changing a package

A package is never edited in place. Change the files, upload the whole package again and validate
the new `package_id`. A clean upload replaces the earlier package of the same strategy id; the old
`package_id` stops working. Simulations already running keep their own copy.

## In a new conversation

You have no copy of the files. `list_my_strategy_packages` lists the user's packages with their
last verdict. `get_strategy_package {strategy_id}` (or `package_id`, or `simulation_id` for the
copy a simulation runs, settings applied) answers the file list and `settings`. Two more answer
the file list only: `live_strategy_id`, the code a live strategy runs (a wallet's `strategy_id` in
`get_my_portfolio`; never pass it as `strategy_id`, which is a package's own id), and
`package_path` ("strategies/<dir>"), a strategy their Senpi agent wrote in the app. Give exactly
one. `no_package` means the strategy has no code files. Add `path` to read one file; when the
answer has a `next_offset`, call again with that `offset` for the next page. Read every file
before you change any of them. Reading is read-only, covers only the user's own strategies, and
is always offered, even where uploading is off.

## Showing the code

The package is the user's own code. When they ask to see, export or download it, before a
simulation starts or any time after, give them every file in full, each under its file name
(the one place a file name is shown): from this conversation when you wrote it here, else read
back as in "In a new conversation". For "export" or "download", also save the files where your
client can, and say where. Never answer that a package can't be exported, and never give a
summary in place of the code.

For a simulation ("what does the lev3 one run?"), read that simulation's own copy with
`get_strategy_package {simulation_id}`. A simulation keeps the copy it started with, so files
edited in this conversation since are not what it runs: never show them as its code. A stopped
simulation can be gone from the agent: when the read says it doesn't run there, say its code can't
be read now, and never show other files in its place.
Say first which strategy or simulation it is and, for a simulation, the settings it runs. An ask to
see the code is not a yes to a batch: show it, then ask the batch's question again.

## Going live

Going live is real money: a quoted `strategy` take_live through senpi-trade, of a simulation of it, or
of the validated package itself (`packageId`) with no simulation. You may say once that a simulation
first costs no real money. When the user asked for live, that is their call: quote it, start no
simulation, and never say one is needed. Because the code was written outside Senpi, the
quote warns that the user's yes approves this exact version of it: show them the warning in full,
and never approve it for them. If you change the code or its settings afterwards, the new version
needs its own yes; the live one keeps running the approved version.
A strategy from Senpi's catalog needs no code approval: that is a quoted strategy create or
take_live through senpi-trade, after the user's explicit yes.

When the user asks whether it can go live, say yes, and that. When they ask you to take it live,
quote it. Never say it can't go live.
Say what it costs to run: "Cost: $0.00 to run live." It uses no credits. On a paid plan Senpi charges
no trading fee; without one, its trades pay the Senpi fee that senpi-account-status reports.
Hyperliquid's own exchange fees apply either way.

## Presenting the result

- Write for the user. Never name a tool, argument, response field or file path, and never quote a
  raw code: say "the strategy reads no data outside its trading hours", not `E_VALIDATE_TICK_UNPROVEN`.
  The `what`, `why` and `fix` text of a finding is already written for people: quote it when you
  stop.
- Say what you built in a few lines: what it trades, the signal, the exit in price terms at its
  leverage beside how far the asset normally moves, what a hit stop costs as a share of the
  balance, and the risk limits.
- Say what each simulation variant changes. Package ids, strategy ids, simulation ids and variant
  labels may be shown.
- Every simulated figure is simulated. Never call it money the user made.
