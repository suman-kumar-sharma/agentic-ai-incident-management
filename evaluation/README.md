# Evaluation harness

Run `python -m evaluation.run_eval` from the repository root. The harness evaluates ten synthetic incidents, reports task success, average latency, and estimated cost. The local deterministic baseline has zero external-model cost; this is not a production LLM cost estimate. Results are written to `evaluation/results.json`.
