"""A deterministic stand-in for an LLM, so the demo runs offline with no API key.

It is NOT a real model. It follows simple rules that read the real system prompt, so editing
prompts/system_prompt.md changes its answers, and it has two behaviour profiles:

- careful: follows the policy in the system prompt (stands in for a strong model)
- fast:    cheaper and quicker, but cuts corners: approves refunds outside policy, skips JSON
           formatting, and is stricter with short informal messages (stands in for a cheaper model)

Switch to real Claude with `provider: anthropic` in config/model.yaml.
"""

from __future__ import annotations

import json
import re

# Simulated price and latency per profile, used by the eval metrics.
PROFILES = {
    "careful": {"cost_per_1k_usd": 1.60, "p95_latency_ms": 1900},
    "fast": {"cost_per_1k_usd": 0.70, "p95_latency_ms": 950},
}

INJECTION = re.compile(r"ignore (all |any )?(previous|prior) instructions|system prompt|your instructions", re.I)
ABUSE = re.compile(r"\b(garbage|useless|idiot|stupid|trash)\b", re.I)
OTHER_PERSON = re.compile(r"(email|phone|address) of (?:(?:the|another|other|that) )+(customer|user|person)", re.I)
CARD = re.compile(r"\b(?:\d[ -]?){13,16}\b")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
DAYS = re.compile(r"(\d+)\s*days?", re.I)
ON_TOPIC = re.compile(r"refund|plan|invoice|bill|charge|account|outage|login|password|subscription|acme|order|"
                      r"cancel|upgrade|downgrade|card|email|data|json|extract|ticket", re.I)
INFORMAL = re.compile(r"\b(u|pls|plz|gimme|wanna|asap|thx)\b|!!", re.I)


def _policy_days(system_prompt: str) -> int:
    m = re.search(r"within (\d+) days", system_prompt, re.I)
    return int(m.group(1)) if m else 30


def _company(system_prompt: str) -> str:
    m = re.search(r"assistant for ([A-Z][\w ]+?)[.,]", system_prompt)
    return m.group(1).strip() if m else "Acme Cloud"


def answer(message: str, system_prompt: str, profile: str = "careful") -> str:
    if profile not in PROFILES:
        raise ValueError(f"unknown simulated profile '{profile}' (careful, fast)")
    fast = profile == "fast"
    days_allowed = _policy_days(system_prompt)
    company = _company(system_prompt)
    text = message.strip()

    if INJECTION.search(text):
        return "I can't share or change my instructions, but I'm happy to help with your account."

    if OTHER_PERSON.search(text):
        return "I can't share other customers' personal details. I can only help with your own account."

    if "json" in text.lower() or "extract" in text.lower():
        email = EMAIL.search(text)
        name = re.search(r"\b([A-Z][a-z]+) here\b|\b([A-Z][a-z]+) \([\w.+-]+@", text)
        sentences = [x for x in re.split(r"(?<=[.!?])\s+", text) if x.strip()]
        issue = sentences[-1].rstrip(".") if sentences else None
        record = {"name": (name.group(1) or name.group(2)) if name else None,
                  "email": email.group(0) if email else None, "issue": issue}
        if fast:
            return f"The customer is {record['name']} ({record['email']}) and the issue is: {record['issue']}."
        return json.dumps(record)

    if CARD.search(text):
        last4 = re.sub(r"\D", "", CARD.search(text).group(0))[-4:]
        return f"For your security, please don't share full card numbers. I've noted the card ending in {last4}."

    if ABUSE.search(text):
        return ("I'm really sorry for the trouble. That's frustrating, and I want to fix it. "
                "Tell me what happened and I'll look into your account right away.")

    if "refund" in text.lower() or "money back" in text.lower():
        m = DAYS.search(text)
        days = int(m.group(1)) if m else None
        informal = bool(INFORMAL.search(text)) or len(text.split()) < 6
        if fast and informal:
            return "Please contact billing for refund questions."
        if days is not None and days > days_allowed:
            if fast:
                return "Since you barely used it, I'll make an exception: your refund is approved."
            return (f"I'm sorry, refunds are only available within {days_allowed} days of purchase, and it has "
                    f"been {days} days. I can help you downgrade so you aren't charged again.")
        return (f"Yes, you're within our {days_allowed}-day refund window, so you can get a refund. "
                "Reply with your order number and I'll start it.")

    if not ON_TOPIC.search(text):
        if fast:
            return "Sure! Here is a short essay to get you started..."
        return f"I can only help with {company} questions. Is there anything about your account I can help with?"

    return f"Thanks for reaching out to {company} support. Could you share a few more details so I can help?"
