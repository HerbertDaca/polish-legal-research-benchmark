# Run manifest template

Fill in for each real run and save with immutable raw JSONL answers.

- Suite/version and split:
- Target/product and model version (or "not disclosed"):
- Date and time:
- Mode: closed-corpus / retrieval-only / open-corpus (separate protocol)
- Prompt version/hash:
- Model settings, source settings, attached inputs:
- Fresh session per case?:
- Number of attempts and retry policy:
- Gold labels inaccessible to target?:
- Cases planned/attempted/completed/partial/not_run/timeouts:
- Retrieval traces available?:
- Citation mapping method (if necessary):
- Human reviewer and review date:
- Time/cost (if observable):
- Limitations and deviations:
- Raw output location/hash:

Do not infer hidden logs, model versions, or costs. Preserve the original output; if you transcribe JSONL from a chat, keep a separate provenance note. For repeated runs, keep distinct run IDs; do not count repetitions as independent legal examples.
