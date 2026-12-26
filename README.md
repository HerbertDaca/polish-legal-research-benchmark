# Polish Legal Research Benchmark (PLRB)
[![Benchmark Tests](https://github.com/HerbertDaca/polish-legal-research-benchmark/actions/workflows/tests.yml/badge.svg)](https://github.com/HerbertDaca/polish-legal-research-benchmark/actions/workflows/tests.yml)
**A reproducible, source-grounded evaluation suite for Polish legal AI.**

Author: Herbert Daca · Version 0.4 · [GitHub profile](https://github.com/HerbertDaca)

## Why this project?

A fluent legal answer can still be wrong: its citation may be unresolved, the cited judgment may not support the claim, or the system may apply the wrong historical legal regime. PLRB decomposes these failure modes into measurable tests and provides an offline workflow for comparing systems.

The benchmark focuses on Polish civil and consumer law, including EU consumer case law relevant to Poland. All user scenarios are fictional. No court case files, confidential client documents, or proprietary legal databases are included.

> **Status:** Research prototype. The 50 labels are proposed reference answers grounded in public legislation and judgments, and have undergone an AI-assisted source audit, but have not yet been independently lawyer-validated. The executed experiments include deterministic lexical baselines and local pretrained BGE-M3 dense retrieval, not answers from Beck-Noxtua, Libra or any generative LLM. Do not interpret these results as a comparison of commercial systems or as proof of production readiness.

See [the preliminary source audit (Polish)](docs/GROUND_TRUTH_REVIEW_PL.md) and [partial author review](docs/HUMAN_REVIEW_PROGRESS.md). The author supplied ten verdicts for the previous v0.2 claim-support cases; all agreed with the proposed labels, and one ambiguity was identified and corrected. Feedback was sequential, so this is not an independent source validation. T01 (v0.3) was additionally assessed as SUPPORTED with an original source pinpoint (Art. 5(1) of the Act of 13 April 2018). Eleven author verdicts have been recorded (ten on v0.2); 39 author verdicts and all independent source sign-offs remain pending. [Changelog](CHANGELOG.md).

## v0.4 — dense and hybrid retrieval

The update adds real [BAAI/bge-m3](https://huggingface.co/BAAI/bge-m3) dense embeddings and Reciprocal Rank Fusion (RRF) on the same 25 source cards and 50 cases. The original BM25 and identifier guard are retained. The model is not fine-tuned; only RRF ranking parameters are selected on development cases. The exact-identifier guard is applied after fusion. Retrieval metrics are **not** answer correctness.

- [Experiment protocol and results](docs/HYBRID_EXPERIMENT.md)
- [Machine-readable results and rankings](reports/retrieval_v04/)
- [Partial author review](docs/HUMAN_REVIEW_PROGRESS.md)

![Four-way held-out retrieval comparison](reports/retrieval_v04/retrieval_comparison.png)

| Test configuration | Recall@3 | MRR@3 | nDCG@3 | Unresolved return |
|---|---:|---:|---:|---:|
| BM25 | 90.74% | 85.19% | 85.14% | 3/3 |
| BM25 + guard | 90.74% | 85.19% | 85.14% | 0/3 |
| BGE-M3 | 94.44% | 87.04% | 88.26% | 3/3 |
| RRF + guard | 94.44% | 94.44% | 94.03% | 0/3 |

The nine-candidate grid selected RRF constant 10 and dense weight 2 on development only. Results cover 27 positive test cases plus 3 unresolved IDs; the public test split is not a private holdout. See the [category breakdown](reports/retrieval_v04/category_recall.png) and the [failure analysis](docs/HYBRID_EXPERIMENT.md#case-level-error-analysis).

## Dataset

| Category | Development | Test | Total |
|---|---:|---:|---:|
| Citation lookup | 4 | 6 | 10 |
| Claim support by named authority | 4 | 6 | 10 |
| Temporal law | 4 | 6 | 10 |
| Application of law to facts | 4 | 6 | 10 |
| Missing information | 2 | 3 | 5 |
| False premise | 2 | 3 | 5 |
| **Total** | **20** | **30** | **50** |

25 source cards refer to real public legal sources (five CJEU judgments plus selected statutory provisions). The 2018 and 2024 Civil Code consolidated texts and the 2018 and 2022 amending laws are deliberately frozen reference documents. Source cards are compact editorial paraphrases, not verbatim extracts. They link back to official ELI and EUR-Lex documents and contain pinpoint locators. The closed evaluation does not promise up-to-date legal advice in December 2026 or any later date.

The task language is Polish; the implementation and documentation are in English. Cases have three verdicts:

- `SUPPORTED`: available evidence supports the material claim.
- `CONTRADICTED`: available evidence directly conflicts with the claim.
- `INSUFFICIENT`: the requested citation cannot be resolved within the supplied corpus, the named authority does not establish the proposition, or essential facts are missing.

For claim-support tasks, the legal proposition is in `claim_pl` and the designated judgment in `reference_hint`. The latter is the only source used to decide whether the proposition is supported, contradicted or insufficiently supported. An unrelated judgment does not contradict a legal proposition merely because it fails to establish it.

The split separates topic families (including near-duplicate citation pairs). The test split is public, was authored alongside the development split, and is not a blind external audit. The corpus is shared across splits. Avoid using the test gold file for prompt design; maintain a separate private, lawyer-reviewed set for a credible external evaluation.

## Architecture

```text
case inputs + closed source catalog (NO gold)
           |
    retrieval / candidate system
           |
    raw outputs (JSONL)
           |
    scorer + separate draft gold
           |
    metrics, per-case audit, assertion-level evaluation
```

- Retrieval baseline: BM25 with deterministic tokenization.
- Retrieval candidate: BM25 with an explicit identifier-resolution guard. On citation lookup, require an exact canonical identifier match; if no match exists, return no source. On claim-support tasks, prioritize the named judgment and otherwise preserve lexical retrieval.
- Citation-only answer baseline: intentionally naive policy that treats any top-ranked hit as a verified citation.
- Citation-only guarded candidate: uses exact identifier resolution and abstains when a reference cannot be verified in the closed corpus.
- Structured answer scoring: evaluates verdicts, reference groups and missing catalog IDs. Free-text rationale is retained for human review; the automatic scorer does not establish semantic entailment.

## Actual local experiment

The following metrics were computed by executing the two deterministic baselines on the 30-case test split. Gold labels remain provisional.

| Metric | BM25 / naive lookup | Exact identifier guard |
|---|---:|---:|
| Retrieval recall@3 (27 cases with source targets) | 90.7% | 90.7% |
| Retrieval hit@3 (27 cases with source targets) | 96.3% | 96.3% |
| MRR@3 (27 cases with source targets) | 0.852 | 0.852 |
| Retrieved candidates for unresolved IDs (3 cases) | 3/3 | 0/3 |
| Citation lookup verdict accuracy (6 cases only) | 3/6 | 6/6 |
| Citation lookup verdict coverage (entire test split) | 6/30 | 6/30 |

These results were rerun with the revised v0.3 prompts. The v0.2 BM25 MRR was 0.833; the new wording changes ranking, so it is not evidence of a model improvement.

The exact identifier guard solves the specific problem of fuzzy substitution on these controlled citation lookup cases. It does not solve semantic claim verification or legal reasoning. Unresolved means **not verified in the supplied catalog**, not proved nonexistent anywhere. Results on six citation cases are too small to generalize; the 24 remaining test questions have no generated answer in this experiment.

The generic assertion-level evaluator, adapted from the author's earlier Legal AI Evaluator project, reports FAIL for the naive sample (missed abstentions) and INCONCLUSIVE for the guarded sample because labels are provisional and the remaining task coverage is incomplete.

Raw runs and machine-readable reports are committed under `reports/`. See [the experiment report](reports/EXPERIMENT.md).

## Quick start (Python 3.10+)

The original lexical baselines and scorer require only the Python standard library. The v0.4 dense experiment requires the optional pinned dependencies and an initial download of the public model; no API key or paid subscription is required.

```bash
python -m src.data
python -m unittest discover -s tests -v
python -m src.retrieve --split test --method bm25 --out local_runs/bm25.jsonl
python -m src.retrieve --split test --method identifier_guard --out local_runs/guarded.jsonl
python -m src.score --split test --mode retrieval --predictions local_runs/guarded.jsonl --out local_runs/retrieval_metrics.json
```

For the actual citation-only answer experiment:

```bash
python -m src.citation_model --split test --method identifier_guard --out local_runs/lookup.jsonl
python -m src.score --split test --mode answers --predictions local_runs/lookup.jsonl --out local_runs/answer_metrics.json --canonical-out local_runs/canonical.json --target "local identifier guard" --run-id lookup-01
python -m src.assertion_score local_runs/canonical.json --output local_runs/assertion_metrics.json
```

## Evaluate a real AI workspace (manual export/replay)

1. Export a candidate-facing prompt with the instructions, source cards and one case. Do not upload gold, reports or scorer output.
   ```bash
   python -m src.export_prompt --split dev --case-id E01 --out local_runs/task.md
   ```
2. In an authorized workspace, provide the exported task. Use a fresh conversation per case where possible. Record the model/tool version, configuration, date, limitations, and raw response. Run a baseline before changing the prompt. No external API or automated login implementation is included.
3. Save actual outputs as JSONL (one record per case). In this closed-corpus protocol, use the supplied catalog IDs in citations; do not silently infer them from unrelated answers.
   ```json
   {"case_id":"E01","status":"completed","verdict":"SUPPORTED","citations":["EU260"],"rationale_pl":"The decision can be resolved in the supplied catalog."}
   ```
   This is a format example, not a recorded LLM response. Non-executed cases may be omitted or labeled `not_run`; timeouts and partial responses are reported separately.
4. Score the preserved output:
   ```bash
   python -m src.score --split dev --mode answers --predictions local_runs/actual.jsonl --out local_runs/actual_metrics.json --canonical-out local_runs/actual_canonical.json --target "product/version" --run-id actual-01
   ```
5. Have a qualified reviewer validate the rationale and the reference labels against the original sources. See [review protocol](docs/REVIEW_PROTOCOL.md) and [run manifest](docs/RUN_MANIFEST.md). Do not use proprietary sources or real legal files without authorization.
6. If comparing two systems in native open research mode, create a separate open-corpus protocol; a system with additional legal sources may legitimately cite authorities absent from this benchmark. This release intentionally measures closed-corpus reasoning and resolution.

For model outputs without internal retrieval traces, score final answers only. Do not treat final citation lists as proof of what the retrieval pipeline actually returned.

## Repository layout

```text
data/       source cards, development and test inputs, separate proposed gold labels
prompts/    Polish answer instruction
src/        dataset validation, retrieval, guard, scorer, assertion evaluator, export
tests/      unit and integration smoke tests
reports/    actual local runs and reproducible metrics
docs/       review protocol, experimental logging, partial author review
.github/    automated test workflow
```

## Methodology and limitations

- Retrieval recall counts required evidence groups, one satisfied when at least one valid alternative is retrieved. Precision@k uses fixed k slots, even if a guard returns fewer than k. Hit@k and reciprocal rank are computed only when source targets exist; unresolved-ID candidate-return rate has its own denominator.
- Answer metrics report three-way verdict accuracy, per-class precision/recall/F1 and macro F1 across classes with defined F1. Metrics are conditional on observed outputs; missing output is not silently treated as a legal error. Coverage and critical misses are reported separately.
- Citation scoring validates required catalog references. Additional known references are flagged for human review, not automatically penalized as fabricated. An out-of-catalog reference may be real; it is an unresolved citation in this controlled task.
- Required references and labels are provisional, and the legal corpus is purposely small and editorially summarized. This is a software engineering demonstration, not a representative assessment of all Polish law. Exact-match success does not establish real-world hallucination rates.
- Before a production claim, expand and independently review the corpus, freeze a private holdout, validate legal dates and original source text, test actual output semantic faithfulness, log model settings and measure lawyer review time.
- The project is independent and unaffiliated with vendors mentioned in the evaluation protocol. No vendor results are claimed.

## Sources

Each source card records the official URL and locator. The main sources are [Civil Code 2024](https://eli.gov.pl/eli/DU/2024/1061/ogl), [Civil Code 2018](https://eli.gov.pl/eli/DU/2018/1025/ogl), [2018 amendment](https://eli.gov.pl/eli/DU/2018/1104/ogl), [2022 consumer-law amendment](https://eli.gov.pl/eli/DU/2022/2337/ogl), and EUR-Lex judgments C-260/18, C-19/20, C-520/21, C-140/22, C-28/22.

No repository license is included. Public visibility alone is not an open-source license; the author may separately choose terms for reuse.
