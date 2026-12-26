"""Interactive-style retrieval over the frozen PLRB source catalog."""
import argparse
import json
from pathlib import Path
from .data import ROOT,index_unique,read_jsonl
from .retrieve import query_text
from .hybrid import HybridRetriever,METHODS
from .vector import BGEEncoder

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--query",required=True)
    p.add_argument("--method",choices=METHODS,default="bm25")
    p.add_argument("--model-dir",type=Path)
    p.add_argument("--reference-hint")
    p.add_argument("--citation-lookup",action="store_true")
    p.add_argument("--k",type=int,default=3)
    p.add_argument("--rrf-constant",type=int)
    p.add_argument("--dense-weight",type=float)
    a=p.parse_args()
    if a.citation_lookup and not a.reference_hint:
        p.error("--citation-lookup requires --reference-hint")
    case={"case_id":"custom","context_pl":a.query,"claim_pl":"","reference_hint":a.reference_hint,
          "category":"citation_lookup" if a.citation_lookup else "custom"}
    sources=index_unique(read_jsonl(ROOT/"data/sources.jsonl"),"source_id")
    constant=a.rrf_constant
    weight=a.dense_weight
    if a.method=="hybrid_identifier_guard":
        if constant is None or weight is None:
            chosen=json.loads((ROOT/"reports/retrieval_v04/dev_tuning.json").read_text())["selected"]
            constant=chosen["constant"] if constant is None else constant
            weight=chosen["dense_weight"] if weight is None else weight
    rankings=None
    engine=HybridRetriever(sources)
    if a.method in ("vector","hybrid_identifier_guard"):
        if not a.model_dir: p.error("--model-dir required for dense retrieval")
        encoder=BGEEncoder(a.model_dir)
        engine=HybridRetriever(sources,encoder.index(sources))
        rankings=engine.rankings(case,encoder.encode([query_text(case)])[0])
    result=engine.retrieve(case,a.method,a.k,rankings,60 if constant is None else constant,1.0 if weight is None else weight)
    print(json.dumps({**result,"sources":[sources[s] for s in result["retrieved_ids"]]},ensure_ascii=False,indent=2))

if __name__=="__main__": main()
