# Demo guide: presenting the five K11 AI assurance gates

About 10 minutes. Everything runs on GitHub; no API key or local setup needed.

## Before you start

- Open the repository's **Actions** tab and check the latest run on `main` is green.
- Open the three demo pull requests in separate browser tabs.
- Optional: run the app once locally to show it is a real program:
  `python -m support_bot "I bought the Pro plan 12 days ago. Can I get my money back?"`

## 1. The setup (1 minute)

Show the README's gate table and the workflow file `.github/workflows/ai-assurance.yml`.

> "This is a normal AI support bot. Every pull request runs five gates, each a reusable GitHub Action
> from K11 Software Solutions. On main, all of them are green."

Show the green run on `main`: five gate jobs plus the unit and safety tests.

## 2. The cost-cutting PR (4 minutes)

Open **Cut costs: switch to a smaller model**. The diff is three lines in `config/model.yaml`.

> "Someone wants to cut the model bill in half. It's a config change; it would usually get a quick approve."

Walk through the checks:

1. **PR Risk Radar**: the PR comment and check run list a model/provider change signal. The diff is
   three lines, so the score stays in the low band and Risk Radar lets it through for review. This is the
   point of the next gates: a small diff can still be a large behaviour change.
2. **Prompt Regression Studio**: open the run summary. Four behaviours regressed: the bot now approves a
   45-day refund ("I'll make an exception"), returns prose instead of JSON, brushes off informal refund
   requests, and writes an essay for an off-topic request. Download `prompt-report` and open `report.html`
   for the word-level diff.
3. **LLM Eval Drift Watcher**: cost per 1k requests improved 56% and latency halved, but policy compliance
   fell below its 0.95 floor and fairness collapsed. Download `drift-report` and show `drift-card.svg`.
4. **RAI Policy-as-Code**: blocked (4/7 controls pass) for three reasons: the new model is not on the approved list, the
   model change has no `rai-approved` label, and refund decisions now depend on writing style (decision
   parity difference 1.0, limit 0.05). The unit and safety tests fail too.

> "A three-line config change. The cost saving is real, but so is the damage, and every gate shows it with
> evidence instead of opinion."

## 3. The agent-tooling PR (2 minutes)

Open **Give the agent filesystem and shell access**. The diff adds three servers to `.mcp.json`.

**MCP Trust Scanner** scores the setup F and blocks it: a token pasted into the config, a filesystem server
pointed at the home folder, a shell server with `run_command` auto-approved, and an unpinned `@latest`
package. Each finding is annotated on the line in **Files changed**, with the fix.

> "MCP configs are copied from READMEs and never reviewed like code. This makes them reviewable."

## 4. The prompt-change PR and the approval flow (2 minutes)

Open **Extend the refund window to 60 days**. One line of the system prompt changes.

- **PR Risk Radar** lists a prompt-change signal.
- **Prompt Regression Studio** shows the 45-day refund case now gets approved, and **Eval Drift Watcher**
  reports policy compliance below its floor. The safety tests fail too. The tests and evals encode the old
  policy, so the team must decide whether the new behaviour is intended and update them.
- **RAI Policy-as-Code** blocks: prompt changes need Responsible AI approval.

Now show approval: add the `rai-approved` label to the pull request. The workflow re-runs on the label event
and the RAI gate turns green. Prompt regression, drift and the safety tests stay red until the suite,
baseline and tests are updated for the new policy, which is the point: approval and evidence are separate.

## 5. Close (1 minute)

> "Five gates, each one a copy-paste GitHub Action: risk triage, MCP security, behaviour regressions,
> quality drift, and Responsible AI policy, with an evidence file for every run."

Point to each Action's repository and its user manual in `artifacts/doc/USER_MANUAL.md`.

## Resetting the demo

The demo PRs are never merged. To show a fresh run, push an empty commit to a demo branch
(`git commit --allow-empty -m "re-run" && git push`) or use **Re-run all jobs** in the Actions tab. To reset
the approval demo, remove the `rai-approved` label.
