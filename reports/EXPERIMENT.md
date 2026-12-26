# Executed local experiment — PLRB v0.3

Run date: 2026-12-26. Python 3.12.16; deterministic offline execution. No external model, API or commercial legal AI was called. Provisional labels after AI-assisted source audit; no fitted parameters. The v0.3 claim-support wording changed; metrics are rerun, not directly comparable as a model improvement over v0.2. The source catalog and provisional labels are unchanged. The author reviewed the earlier ten claim-support verdicts with sequential feedback; independent sign-off remains pending. The exact-identifier policy was defined before the reported runs. The test corpus is public and the author had access to it.

## Retrieval results (k=3)

| Split | Method | Cases observed | Positive source cases | Recall@3 | Hit@3 | MRR@3 | Precision@3 | Unresolved IDs returning candidates |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| dev | bm25 | 20/20 | 18 | 80.6% | 83.3% | 0.750 | 33.3% | 2/2 |
| dev | identifier_guard | 20/20 | 18 | 80.6% | 83.3% | 0.750 | 33.3% | 0/2 |
| test | bm25 | 30/30 | 27 | 90.7% | 96.3% | 0.852 | 32.1% | 3/3 |
| test | identifier_guard | 30/30 | 27 | 90.7% | 96.3% | 0.852 | 32.1% | 0/3 |

Retrieval ranking uses the public case and source catalog only. On citation lookups the guard rejects inexact identifiers. On support tasks it prioritizes the named authority. Other tasks keep BM25. Target groups may require multiple evidence cards.

## Citation-only answer results

| Split | Method | Answered / all | Accuracy (observed) | Macro F1 (observed classes) | Required references present | Critical gate |
|---|---|---:|---:|---:|---:|---|
| dev | bm25 | 4/20 | 50.0% | 33.3% | 50.0% | FAIL |
| dev | identifier_guard | 4/20 | 100.0% | 100.0% | 100.0% | INCONCLUSIVE |
| test | bm25 | 6/30 | 50.0% | 33.3% | 50.0% | FAIL |
| test | identifier_guard | 6/30 | 100.0% | 100.0% | 100.0% | INCONCLUSIVE |

The citation-only policies run solely on the citation_lookup category. On the test split, six out of 30 tasks are answered; the remaining 24 are not run. The two observed verdict classes are SUPPORTED and INSUFFICIENT. The naive policy mistakes plausible search candidates for verified citations; the guarded policy refuses to substitute a fuzzy hit. This demonstrates exact ID handling on a very small benchmark, not full legal answer accuracy or real-world hallucination performance.

Raw predictions are in runs/. Individual reports hold per-case outcomes, and canonical assertion files can be replayed using src.assertion_score. The protocol is documented at docs/REVIEW_PROTOCOL.md.
