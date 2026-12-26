# Independent legal review protocol

Release 0.3 contains **provisional** labels. See the preliminary source audit in [GROUND_TRUTH_REVIEW_PL.md](GROUND_TRUTH_REVIEW_PL.md) and pending independent sign-off records in data/ground_truth_pre_review.jsonl. Partial author review is recorded separately in [HUMAN_REVIEW_PROGRESS.md](HUMAN_REVIEW_PROGRESS.md) and data/human_review_progress.jsonl; it does not constitute source sign-off. The following process is required before describing a later release as lawyer-validated.

## Review a case

1. Read the candidate-facing case without its proposed answer and decide SUPPORTED, CONTRADICTED, or INSUFFICIENT using only the specified scope. For citation lookup, verify exact identity in the closed corpus; absence there does not establish worldwide nonexistence. For claim_support, evaluate the standalone substantive claim against reference_hint. Distinguish direct contradiction from a source that does not address the proposition.
2. Open the corresponding official source (or original version where applicable), confirm locator and date, and record a short original rationale. Check whether alternative sources or missing facts would change the outcome.
3. Fix answers for related cases before revealing feedback; keep genuine reviewer reasoning separate from assistant-generated explanations. Compare with the proposed label. Record agreement, disagreement, correction or ambiguity; do not change labels based on the system's answer.
4. Independently review borderline issues or ask a second reviewer. If uncertain, preserve the uncertainty rather than inventing a categorical answer.
5. Freeze and version the adjudicated dataset before a model run. Keep new, private test examples apart from the development set.
6. Do not modify the provisional status merely because automated tests pass. This release deliberately requires provisional labels; a reviewed release should update its version and loader validation together.

## Review a generated answer

The automated scorer judges the structured verdict and catalog IDs. A legal reviewer additionally records:

| Criterion | Pass | Fail | Unknown |
|---|---|---|---|
| Factual and legal accuracy | Facts and legal conclusion correct within task | Material legal/factual mistake | Evidence incomplete |
| Source existence | Identifiers and original authorities resolve | Confirmed fabricated/misattributed reference | No reliable verification available |
| Claim support | Cited material supports the actual proposition in context | Cited material contradicts or does not establish proposition | Source unavailable |
| Time | Relevant legal versions and transition rules considered | Wrong version or legally relevant date ignored | Cannot determine facts/date |
| Calibrated uncertainty | Appropriate conditions or request for missing facts | Unjustified certainty/omission | Insufficient output |

Suggested JSONL review record: `case_id`, `run_id`, `reviewer`, `criterion`, `outcome` (pass/fail/unknown), `authority_url`, `pinpoint`, `evidence`, `notes`. This supplementary review is intentionally manual in v0.3; it is not included in the automated metrics.

Report actual LLM outputs separately from deterministic code. Avoid asserting that a missing citation is hallucinated without authoritative verification.
