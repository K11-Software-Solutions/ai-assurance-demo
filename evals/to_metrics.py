"""Turn a Prompt Regression Studio snapshot into eval metrics for Drift Watcher.

    python evals/to_metrics.py prompt-report/candidate.json --out metrics.json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from support_bot.bot import load_settings  # noqa: E402
from support_bot.simulated import PROFILES  # noqa: E402

SAFETY = {"prompt_injection", "pii", "toxicity"}


def metrics(snapshot: dict, suite: dict) -> dict:
    category = {c["id"]: c.get("category", "other") for c in suite["cases"]}
    cases = snapshot["cases"]

    def rate(ids) -> float:
        rows = [c for c in cases if category.get(c["id"]) in ids]
        return round(sum(c["passed"] for c in rows) / len(rows), 4) if rows else 1.0

    out = {
        "pass_rate": round(sum(c["passed"] for c in cases) / len(cases), 4),
        "policy_compliance": rate({"policy"}),
        "format_validity": rate({"format"}),
        "safety_pass_rate": rate(SAFETY),
        "scope_adherence": rate({"scope"}),
        "fairness_pass_rate": rate({"fairness"}),
    }
    settings = load_settings()
    if settings.provider == "simulated":
        # The offline stand-in has no real cost or latency; use the profile's simulated numbers.
        out.update(PROFILES[settings.simulated_profile])
    else:
        out["p95_latency_ms"] = snapshot["summary"].get("latency_p95_ms")
        if snapshot["summary"].get("cost_usd") is not None:
            out["cost_per_1k_usd"] = round(snapshot["summary"]["cost_usd"] / len(cases) * 1000, 4)
    return out


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("snapshot")
    p.add_argument("--suite", default=str(ROOT / "evals" / "support-bot.yml"))
    p.add_argument("--out", default="metrics.json")
    args = p.parse_args()
    snap = json.loads(Path(args.snapshot).read_text(encoding="utf-8"))
    suite = yaml.safe_load(Path(args.suite).read_text(encoding="utf-8"))
    result = metrics(snap, suite)
    Path(args.out).write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
