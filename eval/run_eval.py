"""Compare the LLM-only baseline with the AI + verifier system on the scenarios.

    uv run python eval/run_eval.py [--n 3]

Every schedule is re-judged by PythonVerifier against the scenario's CORRECT values
(not what the LLM parsed), so a parsing mistake can't make a bad schedule look valid.
Writes results/eval_<timestamp>.json and results/eval_summary.md.
"""
import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import openai  # noqa: E402

from planner import config  # noqa: E402
from planner.agent import plan  # noqa: E402
from planner.baseline import plan_baseline  # noqa: E402
from planner.catalog import load_catalog  # noqa: E402
from planner.llm import LLM  # noqa: E402
from planner.models import StudentPreferences  # noqa: E402
from planner.verifier import PythonVerifier, make_verifier  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
TEMPERATURE = 0.3


def judge(ids, truth, catalog, judge_verifier):
    """Facts about one proposed schedule, measured against the correct values."""
    hallucinated = any(i not in catalog.sections for i in ids)
    valid = bool(ids) and judge_verifier.verify(ids, truth, catalog.for_student(truth.completed_courses)).valid
    days = {d for i in ids if i in catalog.sections for m in catalog.sections[i].meetings for d in m.day_set()}
    pref_ok = not (set(truth.avoid_days) & days) if truth.avoid_days else None
    return {"ids": ids, "valid": valid, "hallucinated": hallucinated, "pref_ok": pref_ok}


def run_one(system, sc, seed, llm, catalog, judge_verifier, loop_verifier):
    truth = StudentPreferences(completed_courses=sc["completed_courses"], min_credits=sc["min_credits"],
                               max_credits=sc["max_credits"], avoid_days=sc["avoid_days"])
    if system == "baseline":
        r = plan_baseline(sc["request"], llm=llm, catalog=catalog, temperature=TEMPERATURE, seed=seed)
        presented = r.attempts[0].section_ids if r.attempts and r.attempts[0].section_ids else None
    else:
        r = plan(sc["request"], llm=llm, verifier=loop_verifier, catalog=catalog,
                 temperature=TEMPERATURE, seed=seed)
        presented = [s.id for s in r.schedule] if r.status == "verified" else None
    p = r.preferences
    return {
        "scenario": sc["id"], "system": system, "seed": seed, "status": r.status,
        "parse_correct": p is not None and set(p.completed_courses) == set(truth.completed_courses)
                         and (p.min_credits, p.max_credits) == (truth.min_credits, truth.max_credits),
        "attempts": [judge(a.section_ids, truth, catalog, judge_verifier) for a in r.attempts],
        "presented": judge(presented, truth, catalog, judge_verifier) if presented else None,
    }


def pct(num, den):
    return "N/A" if den == 0 else f"{100 * num / den:.1f}% ({num}/{den})"


def metrics(runs):
    attempts = [a for r in runs for a in r["attempts"]]
    shown = [r["presented"] for r in runs if r["presented"]]
    prefs = [s["pref_ok"] for s in shown if s["pref_ok"] is not None]
    first_bad = [r for r in runs if r["attempts"] and not r["attempts"][0]["valid"]]
    return {
        "Schedule Validity Rate (final output)": pct(sum(s["valid"] for s in shown), len(shown)),
        "Schedule Validity Rate (per attempt)": pct(sum(a["valid"] for a in attempts), len(attempts)),
        "Hallucination Rate (final output)": pct(sum(s["hallucinated"] for s in shown), len(shown)),
        "Hallucination Rate (per attempt)": pct(sum(a["hallucinated"] for a in attempts), len(attempts)),
        "Preference Satisfaction": pct(sum(prefs), len(prefs)),
        "Revision Success Rate": pct(sum(bool(r["presented"] and r["presented"]["valid"]) for r in first_bad),
                                     len(first_bad)) if runs[0]["system"] == "full" else "N/A",
        "Schedule Generation Success Rate": pct(sum(bool(s["valid"]) for s in shown), len(runs)),
        "Average Generation Attempts": f"{sum(len(r['attempts']) for r in runs) / len(runs):.2f}",
        "Invalid Output Rate": pct(sum(not s["valid"] for s in shown), len(runs)),
        "Parse Accuracy": pct(sum(r["parse_correct"] for r in runs), len(runs)),
    }


FORMULAS = """\
- **Validity (final output):** valid schedules shown to the student / schedules shown.
- **Validity (per attempt):** valid drafts / all drafts (malformed drafts count as invalid).
- **Hallucination:** schedules containing a section ID not in the catalog / schedules (final or per attempt).
- **Preference Satisfaction:** shown schedules with no class on an avoided day / shown schedules in scenarios that have avoid_days. Interests are not scored.
- **Revision Success:** runs whose first draft was invalid but whose final output is valid / runs whose first draft was invalid.
- **Generation Success:** runs that showed a valid schedule / all runs.
- **Average Attempts:** drafts / runs (the baseline always makes 1).
- **Invalid Output Rate:** runs that showed an invalid schedule / all runs.
- **Parse Accuracy:** runs whose parsed completed courses and credit range match the scenario / all runs.
- Every schedule is re-checked against the scenario's correct values with the Python reference checker."""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=3, help="runs per scenario (seeds 0..n-1)")
    ap.add_argument("--verifier", choices=["lean", "python"], default=config.VERIFIER,
                    help="verifier used inside the AI + FM loop (judging always uses the Python checker)")
    args = ap.parse_args()

    catalog = load_catalog()
    scenarios = json.loads((ROOT / "eval" / "scenarios.json").read_text())["scenarios"]
    llm, judge_verifier, loop_verifier = LLM(), PythonVerifier(), make_verifier(args.verifier)

    runs = []
    try:
        for seed in range(args.n):
            for sc in scenarios:
                for system in ("baseline", "full"):
                    r = run_one(system, sc, seed, llm, catalog, judge_verifier, loop_verifier)
                    runs.append(r)
                    shown = r["presented"]
                    print(f"seed {seed} {sc['id']:<13} {system:<8} {r['status']:<11} "
                          f"attempts={len(r['attempts'])} shown={shown['ids'] if shown else None} "
                          f"valid={shown['valid'] if shown else '-'}", flush=True)
    except openai.APIConnectionError:
        sys.exit(f"Can't reach Ollama at {config.BASE_URL}. Is `ollama serve` running?")
    except openai.APIStatusError as e:
        sys.exit(f"Model not available: {e}. Run `ollama pull {config.CHAT_MODEL}` "
                 f"and `ollama pull {config.EMBED_MODEL}`.")

    base = metrics([r for r in runs if r["system"] == "baseline"])
    full = metrics([r for r in runs if r["system"] == "full"])

    out_dir = ROOT / "results"
    out_dir.mkdir(exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M")
    meta = {"model": config.CHAT_MODEL, "embed_model": config.EMBED_MODEL, "loop_verifier": loop_verifier.name,
            "judge": judge_verifier.name,
            "temperature": TEMPERATURE, "runs_per_scenario": args.n, "scenarios": len(scenarios)}
    (out_dir / f"eval_{stamp}.json").write_text(json.dumps({"meta": meta, "runs": runs}, indent=2))

    lines = [f"# Evaluation results ({stamp})", "",
             f"Model `{config.CHAT_MODEL}`, temperature {TEMPERATURE}, {len(scenarios)} scenarios × "
             f"{args.n} seeds. Verifier in the loop: {loop_verifier.name}. "
             f"Every schedule re-checked by: {judge_verifier.name}.", "",
             f"| Metric | LLM-Only Baseline | AI + Formal Methods ({loop_verifier.name}) |", "|---|---|---|"]
    lines += [f"| {k} | {base[k]} | {full[k]} |" for k in base]
    lines += ["", "## How each metric is computed", "", FORMULAS, ""]
    (out_dir / "eval_summary.md").write_text("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
