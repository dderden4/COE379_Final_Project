# Evaluation results (20261206_1805)

Model `qwen3:8b`, temperature 0.3, 10 scenarios × 3 seeds. Verifier in the loop: Lean verifier (formally proved checker). Every schedule re-checked by: Python reference checker.

| Metric | LLM-Only Baseline | AI + Formal Methods (Lean verifier (formally proved checker)) |
|---|---|---|
| Schedule Validity Rate (final output) | 50.0% (15/30) | 100.0% (22/22) |
| Schedule Validity Rate (per attempt) | 50.0% (15/30) | 32.8% (22/67) |
| Hallucination Rate (final output) | 0.0% (0/30) | 0.0% (0/22) |
| Hallucination Rate (per attempt) | 0.0% (0/30) | 0.0% (0/67) |
| Preference Satisfaction | 33.3% (3/9) | 0.0% (0/7) |
| Revision Success Rate | N/A | 71.4% (20/28) |
| Schedule Generation Success Rate | 50.0% (15/30) | 73.3% (22/30) |
| Average Generation Attempts | 1.00 | 2.23 |
| Invalid Output Rate | 50.0% (15/30) | 0.0% (0/30) |
| Parse Accuracy | 90.0% (27/30) | 90.0% (27/30) |

## How each metric is computed

- **Validity (final output):** valid schedules shown to the student / schedules shown.
- **Validity (per attempt):** valid drafts / all drafts (malformed drafts count as invalid).
- **Hallucination:** schedules containing a section ID not in the catalog / schedules (final or per attempt).
- **Preference Satisfaction:** shown schedules with no class on an avoided day / shown schedules in scenarios that have avoid_days. Interests are not scored.
- **Revision Success:** runs whose first draft was invalid but whose final output is valid / runs whose first draft was invalid.
- **Generation Success:** runs that showed a valid schedule / all runs.
- **Average Attempts:** drafts / runs (the baseline always makes 1).
- **Invalid Output Rate:** runs that showed an invalid schedule / all runs.
- **Parse Accuracy:** runs whose parsed completed courses and credit range match the scenario / all runs.
- Every schedule is re-checked against the scenario's correct values with the Python reference checker.
