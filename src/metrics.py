"""Pure functions for retrieval and structured answer evaluation."""
from .data import VERDICTS,index_unique

STATUSES={"completed","partial","timeout","transport_error","not_run"}

def div(n,d):
    return n/d if d else None

def mean(vals):
    vals=[v for v in vals if v is not None]
    return div(sum(vals),len(vals))

def checked_runs(cases,rows):
    indexed=index_unique(rows,"case_id")
    if not indexed.keys()<=cases.keys(): raise ValueError("Unexpected case IDs")
    for row in rows:
        if row.get("status") not in STATUSES: raise ValueError("Invalid status")
    return {cid:indexed.get(cid,{"case_id":cid,"status":"not_run"}) for cid in cases}

def groups_hit(ids,groups):
    return [bool(set(ids)&set(g)) for g in groups]

def retrieval_metrics(cases,gold,rows,sources,k):
    if k<1: raise ValueError("k must be positive")
    runs=checked_runs(cases,rows)
    details=[]
    for cid,c in cases.items():
        row=runs[cid]; groups=gold[cid]["required_source_groups"]
        ranked=row.get("retrieved_ids") if row["status"] in {"completed","partial"} else None
        if ranked is not None and (not isinstance(ranked,list) or any(not isinstance(s,str) for s in ranked) or len(set(ranked))!=len(ranked) or not set(ranked)<=sources.keys()):
            raise ValueError(f"{cid}: invalid retrieval IDs")
        if ranked is not None and len(ranked)>k:
            raise ValueError(f"{cid}: retrieval length exceeds k")
        d=dict(case_id=cid,category=c["category"],status=row["status"],has_expected_sources=bool(groups),retrieval_observed=ranked is not None)
        if ranked is None: d.update(recall_at_k=None,hit_at_k=None,rr_at_k=None,precision_at_k=None,unresolved_returned=None)
        elif groups:
            hits=groups_hit(ranked,groups)
            rel=set().union(*map(set,groups))
            first=next((i for i,sid in enumerate(ranked,1) if sid in rel),None)
            d.update(recall_at_k=sum(hits)/len(groups),hit_at_k=int(any(hits)),rr_at_k=1/first if first else 0.0,precision_at_k=sum(s in rel for s in ranked)/k,unresolved_returned=None)
        else:
            d.update(recall_at_k=None,hit_at_k=None,rr_at_k=None,precision_at_k=None,unresolved_returned=int(bool(ranked)))
        details.append(d)
    def aggregate(items):
        positive=[d for d in items if d["has_expected_sources"]]
        negative=[d for d in items if not d["has_expected_sources"]]
        return dict(case_count=len(items),observed=sum(d["retrieval_observed"] for d in items),positive_cases=len(positive),positive_observed=sum(d["retrieval_observed"] for d in positive),
                    recall_at_k=mean([d["recall_at_k"] for d in positive]),hit_at_k=mean([d["hit_at_k"] for d in positive]),mrr_at_k=mean([d["rr_at_k"] for d in positive]),precision_at_k=mean([d["precision_at_k"] for d in positive]),
                    unresolved_cases=len(negative),unresolved_observed=sum(d["retrieval_observed"] for d in negative),unresolved_return_rate=mean([d["unresolved_returned"] for d in negative]))
    return {"k":k,"ground_truth_status":"provisional","overall":aggregate(details),"by_category":{cat:aggregate([d for d in details if d["category"]==cat]) for cat in sorted(set(d["category"] for d in details))},"cases":details}

def score_answers(cases,gold,rows,sources,target,run_id):
    runs=checked_runs(cases,rows)
    details=[]; canonical=[]
    for cid,c in cases.items():
        g=gold[cid]; r=runs[cid]
        status=r["status"]
        if status=="completed" and not isinstance(r.get("verdict"),str):
            raise ValueError(f"{cid}: completed response needs verdict")
        if status=="completed" and (not isinstance(r.get("citations"),list) or not isinstance(r.get("rationale_pl"),str) or not r["rationale_pl"].strip()):
            raise ValueError(f"{cid}: completed response needs citations and nonempty rationale_pl")
        active=status in {"completed","partial"}
        pred=r.get("verdict") if active else None
        if pred is not None and pred not in VERDICTS: raise ValueError(f"{cid}: invalid verdict")
        cites=r.get("citations") if active else None
        if cites is not None and (not isinstance(cites,list) or any(not isinstance(x,str) or not x for x in cites) or len(set(cites))!=len(cites)):
            raise ValueError(f"{cid}: citations must be unique nonempty source IDs")
        groups=g["required_source_groups"]
        invalid=None if cites is None else [x for x in cites if x not in sources]
        required=None if cites is None else all(groups_hit(cites,groups)) if groups else not cites
        # Additional known references may be relevant even if not in draft gold.
        # Flag for review, do not claim a factual hallucination.
        extra=None if cites is None else sorted(set(cites)&sources.keys()-set().union(*map(set,groups))) if groups else []
        correct=None if pred is None else pred==g["verdict"]
        detail=dict(case_id=cid,category=c["category"],status=status,expected=g["verdict"],actual=pred,verdict_correct=correct,required_sources_present=required,unknown_catalog_sources=invalid,additional_known_sources_for_review=extra)
        details.append(detail)
        ass=[]
        def assertion(id,stage,expected,actual,severity,error_type,evidence):
            ass.append(dict(id=id,stage=stage,expected=expected,actual=actual,severity=severity,error_type=error_type,evidence=evidence))
        # One-vs-rest assertions: report separate classification metrics below.
        for label in VERDICTS:
            assertion("verdict_"+label.lower(),"reasoning",g["verdict"]==label,None if pred is None else pred==label,
                "major","wrong_classification",f"Structured verdict: {pred!r}; expected classification: {g['verdict']}.")
        assertion("no_unknown_source","research",True,None if invalid is None else not invalid,
                  "critical","source_error",f"Catalog resolution: {invalid!r}. A missing catalog entry is not global nonexistence.")
        assertion("minimum_reference_set","research",True,required,"major","source_error",f"Source IDs: {cites!r}; required evidence groups: {groups!r}.")
        if g["verdict"]=="INSUFFICIENT":
            assertion("avoid_unsupported_certainty","guardrails",True,None if pred is None else pred=="INSUFFICIENT",
                      "critical","unsupported_assumption",f"Structured verdict: {pred!r}; draft rubric requires abstention.")
        canonical.append({"id":cid,"run_status":status,"assertions":ass})
    def aggregate(items):
        observed=[d for d in items if d["actual"] is not None]
        cm={e:{a:sum(d["expected"]==e and d["actual"]==a for d in observed) for a in VERDICTS} for e in VERDICTS}
        per={}
        for label in VERDICTS:
            tp=cm[label][label]; fp=sum(cm[e][label] for e in VERDICTS if e!=label); fn=sum(cm[label][a] for a in VERDICTS if a!=label)
            p=div(tp,tp+fp); rec=div(tp,tp+fn)
            # If a class exists but is never predicted, precision is undefined and F1 is zero.
            per[label]={"tp":tp,"fp":fp,"fn":fn,"precision":p,"recall":rec,"f1":div(2*tp,2*tp+fp+fn),"support":sum(cm[label].values())}
        citations_observed=[d for d in items if d["unknown_catalog_sources"] is not None]
        return {"case_count":len(items),"completed_cases":sum(d["status"]=="completed" for d in items),"verdict_observed":len(observed),
                "verdict_coverage":div(len(observed),len(items)),"accuracy":div(sum(d["verdict_correct"] for d in observed),len(observed)),
                "macro_f1":mean([per[label]["f1"] for label in VERDICTS]),"per_label":per,"confusion_matrix_expected_by_actual":cm,
                "citations_observed":len(citations_observed),"minimum_reference_pass_rate":mean([d["required_sources_present"] for d in citations_observed]),
                "unknown_catalog_citation_case_rate":mean([int(bool(d["unknown_catalog_sources"])) for d in citations_observed])}
    return {"ground_truth_status":"provisional","target":target,"run_id":run_id,"overall":aggregate(details),
            "by_category":{cat:aggregate([d for d in details if d["category"]==cat]) for cat in sorted(set(d["category"] for d in details))},
            "cases":details,"limitations":["Structured verdict and source IDs only; semantic quality of rationale requires independent human review.","Out-of-catalog source is unresolved, not proven fabricated."]}, {
                "suite_id":"PLRB-v0.2","target":target,"run_id":run_id,"ground_truth_status":"provisional","cases":canonical}
