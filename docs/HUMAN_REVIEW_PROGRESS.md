# Partial author review — v0.3

On 26 December 2026, the author supplied ten verdicts for the v0.2 claim-support block (S01–S10). All ten agreed with the proposed labels. No source pinpoint was supplied by the author; S10 received a substantive methodological comment, not an independent legal-source sign-off. Feedback was delivered after individual answers, so related questions may have been cued. These are author review observations, not a fully blind external validation or a model-accuracy result.

- S01–S09: nine label-only agreements.
- S10: INSUFFICIENT plus an ambiguity objection: saying "the proposition follows from the judgment" could itself be false, even when the judgment is simply silent on the substantive issue. The revised case makes the proposition and designated source separate fields. A direct substantive conflict is CONTRADICTED, whereas silence/irrelevance is INSUFFICIENT.
- S06 and S08: explicitly limit the propositions to invalidity caused by unfair terms without which the contract cannot continue. S09 likewise specifies the cause of invalidity. The AI-assisted audit suggested these scope refinements.
- All ten claim-support prompts have been normalised to separate the proposition from the named authority. No case IDs, splits, gold verdicts or required evidence groups changed. These revised prompts have not yet received independent human source sign-off.
- Forty cases have no author verdict yet; resume at T01 (temporal law). For related cases collect independent answers before giving feedback. Record a pinpoint and brief original reasoning where available.
- All 50 gold labels retain **provisional** status. Independent source sign-off remains pending for all 50.

Machine-readable progress: [data/human_review_progress.jsonl](../data/human_review_progress.jsonl). The reviewed_version field refers to the original questions, not a claim that the revised text was independently approved. The original source audit is retained separately. The record intentionally omits private conversation text; the author's methodological note is summarized.

For development: preserve versioned datasets, record the actual reviewer response, and never populate independent sign-off or legal-source rationales from assistant feedback. The public test split is not a private holdout.
