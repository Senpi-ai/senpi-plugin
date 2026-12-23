# Senpi AI Pro

Senpi is an AI quant engineer for Hyperliquid. This plugin connects your AI assistant — Claude, ChatGPT, Codex, Cursor, Grok, Grok Bot, Grok Build, Hermes Agent or Muse — to Senpi's research tools: what's moving and why, ranked market signals, smart-money positioning, trader due diligence, the strategy catalog, and your own portfolio and trade history. It also runs simulations on HyperSim, Senpi's simulated Hyperliquid exchange: variations of a strategy that trade with virtual money against Hyperliquid's live order book, on your own Senpi agent, so you can find the ones that work.

Simulations use your Senpi credits. Signed in, it can also act on your real Senpi account: place and close trades, set stops, start, change, take live and close strategies, and move funds between your own Senpi wallets. Every real-money action is quoted first and runs only after your yes in the chat. Deposits and withdrawals stay in your Senpi account at [senpi.ai](https://senpi.ai).

**Quick start.** In any of these apps, send your AI this prompt, and it follows the setup steps for its own app:

```text
Set up Senpi from senpi.ai/agents.md. Then research, code and simulate a trading strategy with me.
```

How HyperSim fills orders, charges fees and funding, and takes a winner live: [How HyperSim works](https://senpi.ai/resources/learn/how-hypersim-works) · [How simulated orders fill](https://senpi.ai/resources/learn/how-simulated-orders-fill-on-senpi) · [Taking a simulation live](https://senpi.ai/resources/learn/take-a-hypersim-simulation-live).

## What it does

| Workflow | Tools |
|---|---|
| **Get started**: setup after you install, or "how do I get started?": checks that Senpi is connected and what your account runs, then a market read with Senpi's signals and three ideas to build as your own strategy, or the check-in when you already run something | `get_account_status`, `list_my_simulations`, `get_my_portfolio`, `get_market_pulse`, `scan_market_signals` |
| **Market Pulse** — cross-asset read: momentum, funding regime, open-interest shifts, smart-money lean | `get_market_pulse` |
| **Signals** — ranked anomalies from Senpi's detectors, with the card and market data behind the top hits | `scan_market_signals`, `read_asset_signal`, `get_asset_market_data` |
| **Asset Read**: one asset, with Senpi's signals and the top traders against the crowd first and the price in one line, then go deeper, watch it on a schedule, or build your own strategy on it and test versions of it with virtual money | `read_asset_signal`, `get_smart_money_flow`, `get_asset_market_data` |
| **Smart Money Radar** — the proven cohort's positioning, what the cohorts did over a window, and recent large moves | `get_smart_money_positioning`, `get_smart_money_flow`, `get_whale_moves` |
| **Trader Research** — rank Hyperliquid traders by window and metric, and who a wallet is | `find_top_traders`, `get_wallet_profile` |
| **Wallet History** — any wallet's closed trades, paged with totals, and its P&L, account value, flows and drawdown over a window | `get_wallet_closed_trades`, `get_wallet_pnl_history` |
| **Market Data** — instrument specs, one asset's candles, order book, open interest and funding, funding extremes across the market | `list_instruments`, `get_asset_market_data`, `get_funding` |
| **4h Leaderboard** — the live board: ranking, asset concentration, one trader's row and positions | `get_leaderboard` |
| **Quant Desk** — read any wallet like a quant: 0-100 quant score, six dimensions, the live book's protection, priced leaks, deep dives, side by side | `get_wallet_analysis`, `get_wallet_positions`, `compare_wallets` (and `find_top_traders` with a size band, `get_my_portfolio` for your wallets) |
| **Strategy Discovery** — browse Senpi's strategy template catalog by goal and risk, and read what other users are simulating on Senpi's Discover page: their settings and results, never their code | `browse_strategy_catalog`, `get_catalog_strategy`, `list_public_simulations`, `get_public_simulation` |
| **Strategy Ideas** — starter ideas for a first strategy, as short theses, with the day the list was written and how to bring it up to date | `list_strategy_ideas` |
| **Portfolio & Trade Review** — your own book, your closed trades reviewed whole with your equity path and your stop events; the wallet-history tools read your own wallets when given no address | `get_my_portfolio`, `get_wallet_closed_trades`, `get_wallet_pnl_history`, `get_my_stop_events` |
| **Account Status** — your plan, remaining credits, points and rank, fee, referral earnings | `get_account_status` |
| **Simulations** — start variations of a strategy on virtual money, watch them, rank them to find the winners, stop the losers | `create_simulations`, `list_my_simulations`, `get_my_simulation`, `quote_simulations`, `stop_simulations`, `resume_simulation` |
| **Check-in**: twice a day or on request, a read of everything you run (your Hypersims, strategies with real money and their stops, Discover, the market, your credits). For your Hypersims it compares your versions on return, Sharpe, max drawdown and profit factor, against their control where there is one, tests the differences a read rests on where it can run the numbers, and recommends which to build more variations of, which to keep running and which to retire. For a strategy with real money it reports facts, risks and your options, and makes no call. Read-only, on your dot in ChatGPT or as a scheduled task | `get_my_portfolio`, `get_wallet_positions`, `get_my_stop_events`, `list_my_simulations`, `get_my_simulation`, `list_public_simulations`, `get_market_pulse`, `read_asset_signal`, `get_account_status` |
| **Strategy Author** — write your own strategy package, put it on your Senpi agent, fix what the checks report, prove it runs, then start it as simulations (`create_simulations` with a `package_id`). To take one live, ask here: your yes to the quote approves that exact code | `upload_strategy_package`, `validate_strategy_package`, `get_strategy_package`, `list_my_strategy_packages` |
| **Trading** — real money on your own Senpi account: open (at the market or at your price, one or several at once), edit and close positions, cancel orders, set ratchet stops, make a strategy wallet for your own trades, start, copy, take live, change and close strategies, and move funds between your own Senpi wallets. Each action is quoted first and needs your yes | `get_my_orders`, `quote`, `trade`, `trade_close`, `ratchet_stop`, `strategy`, `strategy_close`, `wallet_move` |

Every tool runs through your connected Senpi account: the connector asks you to sign in to Senpi when you add it. The market, research, catalog and Discover tools read public data; the portfolio, trade-review, account and simulation tools read only your own account. Six tools change your simulations and packages: `create_simulations` and `resume_simulation` start simulations, `stop_simulations` stops them, `share_simulation` makes one public or private, `upload_strategy_package` puts a strategy package on your own Senpi agent, and `validate_strategy_package` test-runs it there. Six act on real money: `trade`, `trade_close`, `ratchet_stop`, `strategy`, `strategy_close` and `wallet_move`, each only with a `quote_id` from `quote` that you said yes to. Every other tool is read-only.

## Example prompts

- "What's moving the markets today?"
- "Scan the market for anomalies"
- "What is smart money doing on ETH?"
- "Who were the best traders this week? Compare the top two."
- "Run Quant Desk on 0x…" with any Hyperliquid wallet address
- "How is my portfolio doing?" once you have signed in to Senpi
- "I'm not sure where to start. Read the market and give me a few ideas to simulate."
- "Run 5 variations of hawk as simulations and tell me which is doing best after an hour"
- "Which of my simulations are winning? Stop the rest."

## Safeguards

- **Real money only with your yes.** Every real-money action is quoted first: your assistant shows you exactly what will run and asks, and the call goes through only with that quote, before it expires, once. Funds move only between your own Senpi wallets; deposits and withdrawals stay in Senpi. Simulations trade with virtual money.
- **Two limits on simulations: your credits and your agent's box.** A simulation starts only while your credits cover the next hour of everything running. Your agent's box follows what your account pays for: every account gets a starting size, and a plan, bought credits or auto top-up raise it. What doesn't fit doesn't start, and the answer says why. One batch holds up to 20 simulations.
- **No grace period for simulations.** When your credits run out, your simulations pause, and they start again by themselves when you add credits. On an active plan, live strategies keep trading.
- **Taking a strategy live**, from a simulation or straight from the package you uploaded, is quoted and needs your yes, like every real-money action. For a strategy written outside Senpi, your yes also approves that exact version of its code. A changed version needs a new yes. Once it is live, changing its settings is approved in the Senpi app.
- **Every tool says what it does.** Each carries `readOnlyHint`, `destructiveHint` and `openWorldHint`. The writes are marked not read-only, and `stop_simulations`, `trade_close`, `ratchet_stop` and `strategy_close` are marked destructive, so your assistant can ask before it runs them.
- Every result carries an `as_of` timestamp and is informational — not financial advice.
- Portfolio tools return data only for the account that signed in via OAuth.
- You can revoke any connected app in one click from Senpi → Connectors.

## What this plugin runs, sends, and fetches

- **Runs:** nothing on your machine. The plugin has no hooks and no local server, and no skill runs a script. The maintainer scripts live only on the `release` branch and are not part of the plugin you install.
- **Sends:** tool calls to `https://senpi-agent-bridge.dev.senpi.ai/connector/pro` over HTTPS. Sign-in is OAuth 2.0 with your Senpi login and happens once, when you add the connector; every tool runs through it, and the account tools read only that account. Nothing else leaves your assistant.
- **Fetches:** market data, trader statistics, strategy catalog entries, the public simulations on Senpi's Discover page, and — when you are signed in — your own portfolio, trade history and simulations.
- **Changes:** only your own account: your simulations and strategy packages when your assistant calls `create_simulations`, `stop_simulations`, `resume_simulation`, `share_simulation`, `upload_strategy_package` or `validate_strategy_package`; and your real positions, stops, strategies and moves between your own Senpi wallets when it calls `trade`, `trade_close`, `ratchet_stop`, `strategy`, `strategy_close` or `wallet_move` with a quote you said yes to.

Privacy policy: <https://senpi.ai/privacy> · Terms: <https://senpi.ai/terms> · Support: <https://senpi.ai/resources/support> · X: [@senpi_ai](https://x.com/senpi_ai)

## Senpi's own promotion

Some results mention Senpi's own paid plans and services, and where to get them:

- **Account status** links to senpi.ai/pricing when you ask about plans.
- **Simulations** show their cost in Senpi credits. When your credits run short, results say how to add more: a top-up, auto top-up or a plan.
- **Going live:** ask for it: taking a strategy or simulation live is quoted first and runs only with your yes.
- **Why Senpi** answers "why Senpi?" with Senpi's own positioning.

Senpi adds no third-party affiliate links or promotion.

## Install

The quick start above works in every app below. The steps here are the same ones it follows, and they install the build of this plugin published to the `dist/pro-dev` branch. Senpi's research-only plugin, **senpi-agent**, has the same skills and tool names: install one or the other, not both. If you have **senpi-agent**, remove it first.

Sign-in is OAuth 2.0 with your Senpi login and happens once, when you add the connector. **Trading** starts ticked when you sign in and lets your assistant trade with real money, each action quoted first and only after your yes: untick it if you don't want that. Manage or disconnect any time at Senpi → Connectors.

### Claude Code

```bash
claude plugin marketplace add "Senpi-ai/senpi-plugin#dist/pro-dev"
claude plugin install senpi-pro@senpi-pro
```

Then `/mcp` inside Claude Code to sign in, and `/reload-plugins` so the plugin loads. Server only, without the skills: `claude mcp add --transport http --scope user senpi-agent https://senpi-agent-bridge.dev.senpi.ai/connector/pro`.

### Claude (claude.ai and Claude Desktop)

Add a custom connector with the URL `https://senpi-agent-bridge.dev.senpi.ai/connector/pro` and sign in to Senpi.

### ChatGPT

In Developer Mode: Plugins → **+** → **Create MCP app**, server URL `https://senpi-agent-bridge.dev.senpi.ai/connector/pro`, authentication OAuth.

### Codex CLI

```bash
codex plugin marketplace add "Senpi-ai/senpi-plugin#dist/pro-dev"
codex plugin add senpi-pro@senpi-pro
codex mcp login senpi-agent
```

### Cursor and Grok Bot

Grok Bot uses your Cursor plugins and connectors. Add the server to `~/.cursor/mcp.json`, then complete the Senpi sign-in when Cursor prompts:

```json
{ "mcpServers": { "senpi-agent": { "url": "https://senpi-agent-bridge.dev.senpi.ai/connector/pro" } } }
```

### Grok (grok.com) and Grok Build

Connectors → **New Connector** → **Custom** → paste `https://senpi-agent-bridge.dev.senpi.ai/connector/pro` and complete sign-in. In Grok Build, add the same URL as an MCP server.

### Hermes Agent

Add `https://senpi-agent-bridge.dev.senpi.ai/connector/pro` under `mcp_servers` in `~/.hermes/config.yaml` with OAuth. The first call of any tool opens the Senpi sign-in in your browser. Approve it, then run `/reload-mcp` or start a new session so the tools load.

The tools that change something start, stop, resume or share simulations, upload or test a strategy package, or act on real money with a quote you said yes to; every other tool is read-only.

### Muse

Add a custom connector with the URL `https://senpi-agent-bridge.dev.senpi.ai/connector/pro`. When Muse asks for a client ID, enter `senpi-muse`. Then sign in to Senpi.

### Anything else that speaks MCP

Server URL `https://senpi-agent-bridge.dev.senpi.ai/connector/pro`, Streamable HTTP transport, OAuth 2.0 (the MCP authorization spec, with discovery documents at `/.well-known/oauth-protected-resource/connector/pro`).

## Troubleshooting

- **No sign-in prompt, or the Senpi tools are missing:** reconnect the connector. In Claude Code run `/mcp`; in Claude, open the plugin's Connectors tab; in other apps, disconnect Senpi in the connector settings and add it again.
- **"Couldn't be read right now" in an answer:** one data source did not respond for that read. The rest of the answer stands; ask again in a minute.
- **"This connection was not granted simulation access":** the connection was made before simulations, or without them. Disconnect Senpi, add it again and approve the access Senpi asks for when you sign in.
- **Signed in, but your portfolio is empty:** the account tools read only the Senpi account you signed in with. Check that it is the account that holds your strategies.
- **No trading tools (no `quote` tool):** either the connector or its sign-in is wrong, or trading is paused. If the connector points at `https://senpi-agent-bridge.dev.senpi.ai/connector/mcp`, the research-only address, or **Trading** wasn't ticked when you signed in: disconnect Senpi, add it again with `https://senpi-agent-bridge.dev.senpi.ai/connector/pro` and tick **Trading** when you sign in. If the address is right and Trading was ticked, AI-app trading is paused for now: nothing is wrong with your setup, and the trading tools come back on their own. Until then, trade in the Senpi app.
- **To remove access:** Senpi → Connectors, then revoke the app.

More fixes, including for connectors in Claude and ChatGPT, are on the [support page](https://senpi.ai/resources/support).

## What's in this repo

| Path | For |
|---|---|
| `plugin.json`, `mcp.json` | Source of truth — the [Agent Plugins](https://agent-plugins.org) standard, which is also what Hermes Agent installs as a portable package; ChatGPT metadata under `extensions["com.openai"]` |
| `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json` | Claude Code plugin + marketplace (generated) |
| `.codex-plugin/plugin.json`, `.agents/plugins/marketplace.json` | Codex CLI and ChatGPT desktop (generated) |
| `.cursor-plugin/plugin.json` | Cursor / Grok Bot marketplace listing (generated) |
| `.grok-plugin/plugin.json` | Grok Build — xAI plugin marketplace (generated) |
| `.mcp.json` | The MCP server, for Claude Code, Cursor, Grok Build and Codex (generated) |
| `skills/` | One skill per workflow: setup, market pulse, one asset's read, signals, smart money, trader research, quant desk, strategy discovery, portfolio, trade review, account status, simulations, the check-in, strategy authoring, and "why Senpi?" |
| `assets/` | Logo for directory listings |

`main` holds only the plugin, and it is what the Claude plugin directory reads. The `release` branch adds the maintainer scripts in `scripts/` and the `package` and `publish` workflows. To change a manifest, edit `plugin.json` or `mcp.json` on `release` and run `python3 scripts/build-manifests.py`; CI fails if the generated copies are stale. Every push to `release` builds the prod and dev archives for OpenAI and ChatGPT as run artifacts. The `publish` workflow builds the plugin for one environment and pushes it to `dist/prod` or `dist/dev` (Senpi's research-only plugin, senpi-agent) or `dist/pro` or `dist/pro-dev` (this plugin, the one the install steps above use); a publish must raise the version. The A/B test harness that compares these skills with the originals lives on the `ab-harness` branch.

If Senpi helps your trading, star this repo so other traders can find it.

## License

Apache-2.0. See [LICENSE](LICENSE).
