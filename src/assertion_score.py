#!/usr/bin/env python3
"""Compute deterministic assertion-level metrics from a canonical legal workflow run."""
import argparse
import collections
import json
from pathlib import Path

STATUSES = {"completed", "partial", "timeout", "transport_error", "not_run"}
SEVERITIES = {"critical", "major", "minor"}


def ratio(n, d):
    return n / d if d else None


def count(rows):
    c = collections.Counter()
    for a in rows:
        e, p = a["expected"], a["actual"]
        c["unknown" if p is None else
          "tp" if e and p else "fn" if e else "fp" if p else "tn"] += 1
    tp, fp, fn, tn, unknown = (c[k] for k in ("tp", "fp", "fn", "tn", "unknown"))
    n = tp + fp + fn + tn
    return dict(tp=tp, fp=fp, fn=fn, tn=tn, unknown=unknown,
                total=len(rows), observed=n, coverage=ratio(n, len(rows)),
                precision=ratio(tp, tp+fp), recall=ratio(tp, tp+fn),
                f1=ratio(2*tp, 2*tp+fp+fn), accuracy=ratio(tp+tn, n))


def required_text(obj, key):
    value = obj.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{key} must be a nonempty string")
    return value


def evaluate(data):
    for k in ("suite_id", "target", "run_id"):
        required_text(data, k)
    if data.get("ground_truth_status") not in {"approved", "provisional"}:
        raise ValueError("ground_truth_status must be approved or provisional")
    cases = data.get("cases")
    if not isinstance(cases, list) or not cases:
        raise ValueError("cases must be a nonempty list")
    all_rows, stages, case_results, errors = [], collections.defaultdict(list), [], []
    seen, statuses = set(), collections.Counter()
    for case in cases:
        cid = required_text(case, "id")
        if cid in seen:
            raise ValueError(f"duplicate case {cid}")
        seen.add(cid)
        status = case.get("run_status")
        if status not in STATUSES:
            raise ValueError(f"invalid run_status in {cid}")
        statuses[status] += 1
        assertions = case.get("assertions")
        if not isinstance(assertions, list) or not assertions:
            raise ValueError(f"missing assertions in {cid}")
        ids = set()
        for a in assertions:
            aid = required_text(a, "id")
            if aid in ids:
                raise ValueError(f"duplicate assertion {cid}/{aid}")
            ids.add(aid)
            for k in ("stage", "error_type", "evidence"):
                required_text(a, k)
            if a.get("severity") not in SEVERITIES:
                raise ValueError(f"invalid severity in {cid}/{aid}")
            if type(a.get("expected")) is not bool or "actual" not in a or (
                a["actual"] is not None and type(a["actual"]) is not bool
            ):
                raise ValueError(f"expected boolean and actual boolean/null required in {cid}/{aid}")
            if status == "not_run" and a["actual"] is not None:
                raise ValueError(f"not_run assertions must be unknown in {cid}/{aid}")
            all_rows.append(a)
            stages[a["stage"]].append(a)
            if a["actual"] is not None and a["actual"] != a["expected"]:
                errors.append({"case_id": cid, "assertion_id": aid, **{
                    k: a[k] for k in ("stage", "severity", "error_type", "expected", "actual", "evidence")
                }})
        cm = count(assertions)
        verdict = "fail" if cm["fp"] + cm["fn"] else "unknown" if cm["unknown"] else "pass"
        case_results.append({"case_id": cid, "run_status": status, "verdict": verdict, **cm})
    overall = count(all_rows)
    critical_errors = sum(e["severity"] == "critical" for e in errors)
    critical_unknown = sum(a["severity"] == "critical" and a["actual"] is None for a in all_rows)
    critical_total = sum(a["severity"] == "critical" for a in all_rows)
    gate = ("FAIL" if critical_errors else
            "INCONCLUSIVE" if critical_unknown or data["ground_truth_status"] == "provisional" or not critical_total else
            "NO_CRITICAL_FAILURE_OBSERVED")
    verdicts = collections.Counter(c["verdict"] for c in case_results)
    return {
        **{k: data[k] for k in ("suite_id", "target", "run_id", "ground_truth_status")},
        "metrics": overall, "by_stage": {s: count(rows) for s, rows in sorted(stages.items())},
        "case_counts": {k: verdicts[k] for k in ("pass", "fail", "unknown")},
        "run_status_counts": {k: statuses[k] for k in sorted(STATUSES)},
        "completed_case_coverage": ratio(statuses["completed"], len(cases)),
        "case_pass_rate": ratio(verdicts["pass"], len(cases)),
        "critical_gate": gate, "critical_assertions": critical_total,
        "critical_errors": critical_errors, "critical_unknown": critical_unknown,
        "errors_by_type": dict(collections.Counter(e["error_type"] for e in errors)),
        "errors_by_severity": dict(collections.Counter(e["severity"] for e in errors)),
        "cases": case_results, "errors": errors,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        result = evaluate(json.loads(args.input.read_text(encoding="utf-8")))
        output = json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
        if args.output:
            if args.output.resolve() == args.input.resolve():
                raise ValueError("output must not overwrite input")
            args.output.write_text(output, encoding="utf-8")
        else:
            print(output, end="")
    except (ValueError, KeyError, TypeError, AttributeError, OSError) as exc:
        parser.exit(2, f"Invalid evaluation: {exc}\n")


if __name__ == "__main__":
    main()
