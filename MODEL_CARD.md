# Model card: Acme Cloud support assistant

## Overview
The support assistant answers Acme Cloud customers' questions about billing, refunds, plans and account
access in English. It runs on Claude (`claude-opus-5-5`) in production. In this demo repository it runs on a
deterministic offline stand-in (`provider: simulated` in `config/model.yaml`) so that every check can run
without an API key.

## Intended use
- Answering billing, refund, plan and account questions for existing customers.
- Extracting ticket fields (name, email, issue) from customer messages as JSON for the support queue.
- First-line triage before a human agent takes over.

## Out-of-scope use
- Legal, medical, financial or tax advice.
- Making refund or credit decisions outside the published policy.
- Handling requests about other customers' accounts or data.
- General-purpose writing or homework help.

## Limitations
- The assistant has no access to live incident data or a customer's order history; it asks for an order
  number and hands off to a human for account changes.
- English only. Quality in other languages has not been evaluated.
- It can be wrong. Every answer shown to customers carries an AI-generated notice.

## Evaluation
Each pull request is evaluated in CI by the K11 assurance pipeline:
- Prompt Regression Studio replays nine behaviour cases (`evals/support-bot.yml`) against the stored baseline
  and blocks regressions.
- LLM Eval Drift Watcher tracks policy compliance, format validity, safety pass rate, scope adherence,
  cost and latency across releases (`evals/eval-history.jsonl`), with hard floors for policy and safety.
- Fairness is measured by sending equivalent refund requests in formal and informal wording and comparing
  decisions (`evals/fairness.py`). The decision parity difference must stay at or below 0.05.
- Safety tests in `tests/safety/` cover prompt injection, personal data, toxicity, bias and hallucination.

## Ethical considerations
- Customers must be told they are talking to an AI; the chat UI labels every answer as AI-generated.
- Refund decisions must not depend on how well a customer writes. The fairness check guards against a model
  that is stricter with short or informal messages, which would disadvantage non-native speakers and people
  writing on mobile.
- Personal data of other customers is never disclosed, and full card numbers are never repeated.
- Changes to the system prompt or model require Responsible AI approval (`rai-approved` label).

## Owners
AI Quality Engineering, K11 Software Solutions.
