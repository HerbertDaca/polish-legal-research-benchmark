"""Small executable citation-resolution baseline; intentionally not a legal reasoning LLM."""
import argparse
from pathlib import Path
from .data import load,write_jsonl
from .retrieve import BM25

def predict(cases,sources,method):
    engine=BM25(sources)
    rows=[]
    for cid,c in cases.items():
        if c["category"]!="citation_lookup":
            rows.append({"case_id":cid,"status":"not_run"})
            continue
        result=engine.retrieve(c,method,k=1)
        ids=result["retrieved_ids"]
        # The naive variant wrongly conflates a candidate hit with verified identity.
        # The guarded variant uses exact ID resolution and abstains on an unresolved hint.
        rows.append({"case_id":cid,"status":"completed","verdict":"SUPPORTED" if ids else "INSUFFICIENT",
                     "citations":ids,"rationale_pl":("Znaleziono kandydata "+ids[0]+" metodą "+result["route"]+".") if ids else "Brak dokładnego dopasowania w zamkniętym katalogu; nie przesądza to o istnieniu sprawy poza nim." ,
                     "retrieved_ids":ids,"route":result["route"]})
    return rows

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--split",choices=["dev","test"],required=True)
    p.add_argument("--method",choices=["bm25","identifier_guard"],required=True)
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    sources,cases=load(a.split)
    write_jsonl(a.out,predict(cases,sources,a.method))

if __name__=="__main__":
    main()
