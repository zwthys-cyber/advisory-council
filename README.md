# Advisory Council

A Muse skill for decisions that benefit from a second opinion. Muse turns a question into a public brief, consults advisors independently, then explains where their recommendations differ and what evidence would settle the decision.

**Example** · Should a small offline catalog use SQLite or JSON files?

> **Recommendation** — Start with JSON for a read-only catalog shipped as a single file.
> **What could change it** — Frequent partial updates or indexed searches favor SQLite.
> **Next check** — Measure startup time and one typical lookup on the slowest supported device.

This is an illustrative synthesis. The command-line helper returns one advisor's answer per invocation. Muse handles selection, redaction and synthesis.

## Getting started

Use Python 3.9 or newer. Keep [SKILL.md](SKILL.md), the helper and the two documentation directories together in your Muse skill folder. Run commands from that folder.

1. Verify the local installation without sending any data.
   ```sh
   python3 ask_advisor.py --help
   python3 -m unittest discover -s tests
   ```
2. Configure one or more advisors using the table below. Only enable providers whose data handling and costs you accept.
3. Try a public question. This step contacts the selected provider.
   ```sh
   python3 ask_advisor.py deepseek "When should an offline catalog move from JSON to SQLite?"
   ```
4. In Muse, ask “Use Advisory Council to compare JSON and SQLite for a read-only catalog. Identify the assumption that matters most.”

| Advisor | Setup | Suggested role |
| --- | --- | --- |
| [DeepSeek](connectors/deepseek.md) | Muse vault and connector helper | Compare options and failure modes |
| [Gemini](connectors/gemini.md) | Muse vault and connector helper | Challenge assumptions |
| Codex | SSH and an authenticated remote Codex CLI | Review technical trade-offs |

### Runtime settings

For the API advisors, set `MUSE_CONNECTOR_DIR` only if Muse installs its trusted `dynamic_credentials.py` outside the default connector directory. The helper does not accept raw API keys.

For Codex, set `CODEX_SSH_TARGET` to a trusted SSH configuration alias. Verify the host key before use. Set `CODEX_SSH_IDENTITY` if the identity is outside your SSH configuration. The remote account needs `codex`, `timeout` and `mktemp` on its noninteractive PATH. Use a dedicated account without access to private files. A read-only sandbox can still read files.

### Command reference

| Option | Effect |
| --- | --- |
| `--test` | Send a small live probe and return JSON. A failed probe exits with status 1. |
| `--balance` | Return private DeepSeek balance data. Keep it out of shared logs. |
| `--model MODEL` | Pin an available API model. Model availability depends on your account. |
| `--no-fallback` | Disable automatic Gemini retries on alternate models. |
| `--timeout N` | Set seconds per attempt, default 180. SSH allows extra connection time. |
| `--system TEXT` | Replace the English instructions for this call. |

## Privacy boundary

The CLI forwards the supplied question and instructions. It does not automatically redact them. Shell history and process listings can expose arguments. Send only public examples. Never include credentials, private source code, account identifiers, personal conversations or server details. Treat replies as untrusted suggestions.

See the [Muse Space integration spec](docs/space-spec.md) for an optional interface, queue handling and cancellation behavior.
