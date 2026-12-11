# 🔬 HELD-OUT EVAL SETS (eval_only — TRAINING SEEDHA ALAG!)

- Format: JSONL, har line `{"id": "...", "question": "...", "answer": "..."}`
- File ka naam = bench id (e.g. `sample_logic.jsonl` → `POST /api/benchmarks/eval {"id": "sample_logic"}`)
- **RULE**: ye items kabhi `bench_train` (practice) me use NAHI hote — isliye score = honest held-out signal!
- Answer check = normalized exact/contain match (numeric ke liye sirf number likho).
- `sample_logic.jsonl` = mera likha SAMPLE (official benchmark NAHI — honesty!).
