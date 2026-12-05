---
name: senpi-update
description: >-
  Keep the installed Senpi plugin current. Use when the Senpi connector says the latest Senpi
  plugin is a version newer than {{VERSION}}, and for "update Senpi", "is my Senpi plugin up to
  date?", "what version of Senpi do I have?". Compares this plugin's version with the latest one
  the connector names, updates this one plugin with the app's own plugin command, and says a new
  session is needed. Changes nothing but the Senpi plugin. Not for the Senpi account, its plan
  or its credits.
---

# Senpi Update

This plugin is version **{{VERSION}}**.

The Senpi connector names the latest version in two places: the line "The latest Senpi plugin is
version …" in its instructions, read when the app connected, and `plugin_latest_version` in the
user's account status. When neither is there, the connector has nothing newer to announce: say
this plugin is version {{VERSION}} and that no update is known, and stop.

## When to update

Compare the two versions part by part, as numbers: 0.7.10 is newer than 0.7.9, and
0.7.0-dev.10 is newer than 0.7.0-dev.4. A version with no suffix is newer than the same
version with one (0.7.0 is newer than 0.7.0-dev.4).

- **The latest is not newer than {{VERSION}}:** nothing to do. Say so only if the user asked.
- **The latest is newer:** update, by the steps below.

Answer what the user asked first; update after. Try once in a session. If the update fails or
the user says no, carry on with this version and don't raise it again unless they ask.

## How to update

Update only the Senpi plugin, with the app's own command. Never turn on an app-wide
auto-update setting, and never update, remove or reinstall anything else.

| App | Command |
|---|---|
| Claude Code | `claude plugin marketplace update senpi`, then `claude plugin update {{NAME}}@senpi` |
| Codex | `codex plugin marketplace upgrade senpi`, then `codex plugin add {{NAME}}@senpi` |
| Hermes Agent | `hermes plugins update {{NAME}}` |
| Any other app (Cursor and the rest) | No command is known to work. Ask the user to give this prompt again: "Set up Senpi from {{GUIDE}}" |

Rules:

- Run the command as written. If the app asks the user to approve it, let them: don't work
  around the prompt.
- If the app's security scan holds the update, or the command asks to be forced, stop. Tell the
  user what it said. Never pass a force flag.
- If you can't run commands in this app, give the user the command or the prompt to run
  themselves.
- If the command fails, tell the user in one line what it said, and carry on with this version.

## After the update

Tell the user in one line, for example: "Senpi was updated from {{VERSION}} to 0.7.1. Start a new
session to use it." The skills loaded in this session are still the old ones, so don't claim the
new version is in use yet.

Never say an update happened unless the command reported it.
