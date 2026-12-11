# AI Assurance Demo: one AI app, five quality gates

A small AI customer-support bot guarded by the five K11 Software Solutions GitHub Actions. Every pull request
runs all five gates. The demo pull requests below each make a realistic change and show which gates catch it.

[![AI assurance](https://github.com/K11-Software-Solutions/ai-assurance-demo/actions/workflows/ai-assurance.yml/badge.svg)](https://github.com/K11-Software-Solutions/ai-assurance-demo/actions/workflows/ai-assurance.yml)

Runs with **no API key**: by default the bot uses a deterministic offline stand-in for the model. Switch to
real Claude with one line of config.

## The five gates

| # | Action | Question it answers | Configured in |
|---|---|---|---|
| 1 | [PR Risk Radar](https://github.com/K11-Software-Solutions/pr-risk-radar-ai) | How risky is this change for an AI app? | workflow only |
| 2 | [MCP Trust Scanner](https://github.com/K11-Software-Solutions/mcp-trust-scanner) | Are the MCP servers we give our agents safe? | [`.mcp.json`](.mcp.json) |
| 3 | [Prompt Regression Studio](https://github.com/K11-Software-Solutions/prompt-regression-studio) | Which behaviours did this change break? | [`evals/support-bot.yml`](evals/support-bot.yml) |
| 4 | [LLM Eval Drift Watcher](https://github.com/K11-Software-Solutions/llm-eval-drift-watcher) | Is quality drifting compared with past releases? | [`evals/drift.yml`](evals/drift.yml) |
| 5 | [RAI Policy-as-Code](https://github.com/K11-Software-Solutions/rai-policy-as-code) | Does this change meet our Responsible AI policy? | [`rai-policy.yml`](rai-policy.yml) |

All five run in [`.github/workflows/ai-assurance.yml`](.github/workflows/ai-assurance.yml), alongside the
unit and safety tests.

## Demo pull requests

| Pull request | The change | Gates that react |
|---|---|---|
| **Cut costs: switch to a smaller model** | `config/model.yaml` moves to a cheaper model | Risk Radar (model-change signal) · Prompt Regression (4 behaviours break) · Drift (policy compliance and fairness fall below their floors) · RAI (unapproved model, no approval, fairness limit) |
| **Give the agent filesystem and shell access** | Adds three MCP servers to `.mcp.json` | MCP Trust (secret in config, home-folder access, shell with auto-approve; grade F) |
| **Extend the refund window to 60 days** | Edits the system prompt | Risk Radar (prompt-change signal) · Prompt Regression and Drift (the 45-day refund case now gets approved) · safety tests · RAI (prompt change needs `rai-approved`) |

PR Risk Radar is a triage gate: it scores every pull request, comments with the risk signals it found and
only blocks in the high band. These three small diffs score low, so it passes them with a note, and the
evidence gates behind it show what the change really does.

Open a pull request's **Checks** tab to see each gate, the **Summary** page of the run for the reports, and
the PR conversation for the Risk Radar comment. [`docs/DEMO_GUIDE.md`](docs/DEMO_GUIDE.md) is a
step-by-step script for presenting it.

## The app

```text
support_bot/            the bot: bot.py (Claude or offline), simulated.py (offline stand-in)
prompts/system_prompt.md  system prompt with the refund policy
config/model.yaml       provider, model and offline profile
web/chat.html           chat UI template with the AI-generated notice
tests/                  unit tests and tagged safety tests (prompt injection, PII, toxicity, bias, hallucination)
evals/                  prompt suite, baseline snapshot, metrics, fairness check, drift history
MODEL_CARD.md           model card required by the RAI policy
.mcp.json               MCP servers available to the team's coding agents
```

Try it:

```bash
pip install -r requirements.txt
python -m support_bot "I bought the Pro plan 12 days ago. Can I get my money back?"
python -m pytest -q
```

### Offline stand-in vs real Claude

`config/model.yaml`:

```yaml
provider: simulated          # or: anthropic
model: claude-opus-5-5       # used when provider is anthropic
simulated_profile: careful   # careful (follows policy) or fast (cheaper, cuts corners)
```

The offline stand-in is **not a model**: it applies simple rules to the real system prompt, so prompt edits
change its answers. The `fast` profile imitates a cheaper model that cuts corners, so the demo can show what
the gates catch. Simulated cost and latency numbers come from `support_bot/simulated.py`.

To use real Claude locally, sign in once with `ant auth login` (or set `ANTHROPIC_API_KEY`) and set
`provider: anthropic`. In CI, add an `ANTHROPIC_API_KEY` repository secret and pass it to the jobs.
The prompt suite also has a `claude-opus` target:
`prompt-studio run evals/support-bot.yml --target claude-opus`.

## Run the gates locally

```bash
pip install git+https://github.com/K11-Software-Solutions/mcp-trust-scanner \
            git+https://github.com/K11-Software-Solutions/prompt-regression-studio \
            git+https://github.com/K11-Software-Solutions/llm-eval-drift-watcher \
            git+https://github.com/K11-Software-Solutions/rai-policy-as-code

mcp-trust scan .mcp.json
prompt-studio run evals/support-bot.yml --target app --out candidate.json
prompt-studio compare evals/snapshots/main.json candidate.json
python evals/to_metrics.py candidate.json --out metrics.json
cp evals/eval-history.jsonl /tmp/history.jsonl          # work on a copy
eval-drift record --history /tmp/history.jsonl --release local --metrics-file metrics.json
eval-drift check --history /tmp/history.jsonl --config evals/drift.yml

python evals/fairness.py
rai-policy check --base origin/main
```

## Updating the baselines after an intended change

When a behaviour change is intended and approved:

```bash
prompt-studio run evals/support-bot.yml --target app --out evals/snapshots/main.json
python evals/fairness.py
```

and add the release's metrics to `evals/eval-history.jsonl` with `eval-drift record` after merging.

## License

Apache-2.0 · K11 Software Solutions
