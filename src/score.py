"""Score recorded retrieval or answer outputs against draft labels."""
import argparse
from pathlib import Path
from .data import load,read_jsonl,write_json
from .metrics import retrieval_metrics,score_answers

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--split",choices=["dev","test"],required=True)
    p.add_argument("--mode",choices=["retrieval","answers"],required=True)
    p.add_argument("--predictions",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--canonical-out",type=Path)
    p.add_argument("--k",type=int,default=3)
    p.add_argument("--target",default="unspecified")
    p.add_argument("--run-id",default="run-001")
    a=p.parse_args()
    paths=[a.predictions.resolve(),a.out.resolve()]
    if a.canonical_out: paths.append(a.canonical_out.resolve())
    if len(set(paths))!=len(paths): p.error("Input/output paths must be different")
    sources,cases,gold=load(a.split,with_gold=True)
    rows=read_jsonl(a.predictions)
    if a.mode=="retrieval":
        if a.canonical_out: p.error("canonical-out is for answer scoring")
        report=retrieval_metrics(cases,gold,rows,sources,a.k)
    else:
        report,canonical=score_answers(cases,gold,rows,sources,a.target,a.run_id)
        if a.canonical_out: write_json(a.canonical_out,canonical)
    report["split"]=a.split
    write_json(a.out,report)
    for k,v in report["overall"].items():
        if not isinstance(v,dict): print(f"{k}: {v}")

if __name__=="__main__":
    main()
