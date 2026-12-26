# Dense and hybrid retrieval — v0.4

## Research question and controlled setup

Does multilingual dense retrieval improve source discovery over lexical BM25 in this small Polish legal research dataset? Does rank fusion preserve complementary signals while the identifier guard prevents resolving unknown citation IDs to superficially similar decisions?

The corpus contains 25 editorial summaries of public sources, not full legislation or judgments. Use identical input text for each backend: title, locator, Polish summary and aliases for each source; Polish context + claim + optional reference hint for each query. No gold answer, required source group or rationale enters embedding inference. BM25 is unchanged (k1=1.2, b=0.75); positive lexical scores only. BGE-M3 uses the published ONNX export from revision `5617a9f61b028005a4858fdac845db406aefb181`, FP32 on CPU using ONNX Runtime with telemetry disabled. Tokenize with the accompanying tokenizer; take the 1024-dimensional first-token output, L2 normalize and rank by cosine similarity, with deterministic source-ID tie breaking. Dense retrieval ranks all 25 cards, without a tuned similarity threshold. Maximum input length is 512 tokens; no query instruction or fine-tuning is used.

| Method | Candidate ranking | Identifier guard |
|---|---|---|
| BM25 | lexical | No |
| BM25 + guard | lexical | Yes |
| BGE-M3 | dense cosine | No |
| Hybrid + guard | weighted RRF | Yes |

For a candidate at rank r in a ranking, RRF adds 1/(c+r) for BM25 and w/(c+r) for dense. Absent candidates contribute zero. Candidates are fused over full rankings before truncation to k=3. The same guard as v0.3 returns exact judgment matches only for explicit citation-lookup tasks; unresolved catalog identifiers return an empty list. It promotes exact matches for other categories where a named judgment is given. It does not determine legal relevance, temporal applicability or whether a source supports a claim.

## Development vs test

20 development cases, 30 public test cases, disjoint IDs and topic families. Freeze the source corpus and the existing provisional labels. Evaluate nine RRF parameter pairs (c ∈ {1, 10, 60}, w ∈ {0.5, 1, 2}) on **development only**, maximizing macro required-group Recall@3, then MRR@3, nDCG@3, lower unresolved return, closeness to w=1 and c=60. Round metric components to 12 digits for ties. Save the selected pair and dev grid to disk before loading test labels; no post-test optimization. There is no independent private holdout. The test data were publicly available before this work and prior BM25 results were known.

## Metrics

- Recall@3: fraction of required evidence groups covered; macro average over cases with expected sources (alternative IDs in a group count as one requirement).
- Hit@3: at least one required evidence group found.
- Precision@3: number of retrieved IDs in the union of provisional relevant IDs divided by 3 (even when fewer than three returned).
- MRR@3: reciprocal rank of first provisional relevant source, zero when absent.
- nDCG@3: binary relevance on the union of relevant IDs; normalize DCG by the ideal ordering of up to three relevant documents. This is document-level, whereas recall is group-level.
- Unresolved return rate: fraction of citation-lookup cases without a catalog match that nevertheless returned one or more candidates. Excluded from positive-case metrics. It is not a global hallucination rate.

The output includes per-case rankings, predicted IDs, missing groups, outside-gold candidates and recall changes relative to BM25. Outside-gold candidates are **not necessarily legally irrelevant**; the catalog and relevance judgments are incomplete. No answer generator is evaluated.

## Reproduce

Python 3.12 recommended; CPU, several GB memory, approximately 2.3 GB model download (model weights not distributed in this repository). An internet connection is required to fetch dependencies and model files.

```bash
python -m venv .venv
# Linux/macOS:
source .venv/bin/activate
# Windows PowerShell instead: .venv\\Scripts\\Activate.ps1
python -m pip install -r requirements.txt
python -m src.download_bge --model-dir models/bge-m3
python -m unittest discover -s tests -v
python -m src.compare_retrieval --model-dir models/bge-m3 --out local_runs/v04 --threads 6 --batch-size 4
```

The runner refuses a nonempty output directory and fails if the model cannot load. No lexical fallback or fabricated embedding vectors are allowed. The output manifest records model and data SHA-256 digests, library versions, hyperparameters and runtime. Standard CI executes deterministic tests without downloading the model; the heavy neural experiment is explicitly reproducible using the command above.

### Interpretation limits

All 50 labels and evidence groups remain provisional; 11 author verdicts (10 on v0.2, one on v0.3) with zero independent legal sign-offs. Tiny, domain-specific, editorial corpus; no full-text chunking, external data, vector database, legal reasoning model, or measurement of customer workflows. A guarded exact-match score is not evidence that RRF itself improves citation verification. A separate hybrid-only ablation and a second independent reviewer/private holdout would improve the study.


For a custom query (ranked source cards, not a legal answer):

```bash
python -m src.search --method hybrid_identifier_guard --model-dir models/bge-m3 --query "Kiedy bank może żądać zwrotu kapitału?"
python -m src.plot_categories --results local_runs/v04
```

The custom search command uses the recorded dev-selected parameters unless explicitly overridden. For a known citation lookup, pass `--citation-lookup --reference-hint C-260/18`.

## Executed results — 26 December 2026

All 50 cases were ranked using each of the four configurations (200 completed retrieval outputs). Model files were downloaded from the pinned official revision; the experiment used Python 3.12.16, ONNX Runtime 1.22.1, tokenizers 0.21.4, and six CPU threads. The recorded end-to-end execution took 50.517 seconds including model loading, reporting and hashing, but excluding model download. This is not a production latency benchmark.

The development grid selected **c=10, w=2** (Recall@3 100%, MRR@3 90.74%, nDCG@3 93.47%, unresolved return 0/2). See [all nine trials](../reports/retrieval_v04/dev_tuning.json). Test results were computed only after parameters were frozen.

| Test method | Recall@3 | Precision@3 | Hit@3 | MRR@3 | nDCG@3 | Unresolved return |
|---|---:|---:|---:|---:|---:|---:|
| BM25 | 90.74% | 32.10% | 96.30% | 85.19% | 85.14% | 3/3 |
| BM25 + identifier guard | 90.74% | 32.10% | 96.30% | 85.19% | 85.14% | 0/3 |
| BGE-M3 | 94.44% | 34.57% | 96.30% | 87.04% | 88.26% | 3/3 |
| RRF + identifier guard | 94.44% | 34.57% | 96.30% | 94.44% | 94.03% | 0/3 |

![Test comparison](../reports/retrieval_v04/retrieval_comparison.png)

![Category breakdown](../reports/retrieval_v04/category_recall.png)

Hybrid improves recall over BM25 by 3.70 percentage points and MRR by 9.26 points. Hybrid and dense recall are identical in aggregate, but they fail on different cases. The guard prevents incorrect candidate return for unknown IDs; this is not evidence that fusion alone solves citation verification. Precision is low partly because the benchmark requests three candidates even if only one is required. The sample is too small and provisional to make statistically robust claims about legal AI in general.

### Case-level error analysis

| Case | Observation |
|---|---|
| T06 | BM25 misses the transitional source AM22; BGE-M3 and hybrid retrieve it, alongside SALE22. |
| A07 | BM25 misses contractual-liability source KC471; dense and hybrid both retrieve KC471 and KC361. |
| S10 | Dense alone misses the specifically designated judgment EU028 because the substantive topic is unrelated to that decision. Exact-ID priority restores it. |
| F03 | Dense alone finds KC3851, but fusion ranks EU019, SALE22 and EU140 above it. Fusion can dilute a useful dense signal. |
| M04 | All four configurations miss KC361 (causation); hybrid returns EU260, KC471, KC484. Multi-issue queries can require multiple evidence groups. |
| E06, E08, E10 | Unguarded methods return superficially related candidates even though the named ID is absent from the frozen catalog. Both guarded methods abstain. |

Future experiments could add a hybrid-only ablation, richer legal chunking, query decomposition, a reranker, and an independent private holdout. Do not select new parameters on these test results.

Raw files: [summary.csv](../reports/retrieval_v04/summary.csv), [test error analysis](../reports/retrieval_v04/test_error_analysis.csv), [dev error analysis](../reports/retrieval_v04/dev_error_analysis.csv), [test full rankings](../reports/retrieval_v04/test_full_rankings.jsonl), [manifest](../reports/retrieval_v04/manifest.json). All four prediction and metric JSON files for each split are saved in that directory. The old v0.3 reports remain unchanged.
