"""Genuinely executable retrieval baselines. No answer key is used at inference."""
import argparse, math, re, unicodedata
from collections import Counter
from pathlib import Path
from .data import ROOT,load,write_jsonl

def normalize(s):
    return unicodedata.normalize("NFKC",s).casefold().replace("ł","l").replace("–","-").replace("‑","-")

def tokens(s):
    return re.findall(r"[^\W_]+",normalize(s),flags=re.UNICODE)

def canonical(s):
    return re.sub(r"\s+","",normalize(s))

class BM25:
    def __init__(self,sources):
        self.sources=sources
        self.docs={k:Counter(tokens(document_text(v))) for k,v in sources.items()}
        self.lengths={k:sum(v.values()) for k,v in self.docs.items()}
        self.avg=sum(self.lengths.values())/len(self.docs)
        df=Counter(t for d in self.docs.values() for t in d)
        self.idf={t:math.log(1+(len(self.docs)-n+.5)/(n+.5)) for t,n in df.items()}

    def rank(self,text):
        q=set(tokens(text))
        def score(k):
            d=self.docs[k]
            return sum(self.idf.get(t,0)*d[t]*2.2/(d[t]+1.2*(.25+.75*self.lengths[k]/self.avg))
                       for t in q if t in d)
        return sorted(((k,score(k)) for k in self.docs),key=lambda p:(-p[1],p[0]))

    def retrieve(self,case,method="bm25",k=3):
        if k<1: raise ValueError("k must be positive")
        query=query_text(case)
        scores=self.rank(query)
        rank=[sid for sid,score in scores if score>0][:k]
        route="lexical"
        if method=="identifier_guard":
            rank,route=apply_identifier_guard(case,self.sources,rank,k,route)
        elif method!="bm25":
            raise ValueError("Unknown method")
        return {"case_id":case["case_id"],"status":"completed","retrieved_ids":rank,"route":route}

def query_text(case):
    return " ".join([case["context_pl"],case["claim_pl"],case.get("reference_hint") or ""])

def document_text(source):
    return " ".join([source["title"],source["locator"],source["summary_pl"],*source["aliases"]])

def apply_identifier_guard(case,sources,rank,k,route):
    """Same exact-identifier rule, independent of the ranking backend."""
    if k<1: raise ValueError("k must be positive")
    hint=case.get("reference_hint")
    rank=list(rank)
    if hint:
        exact=[sid for sid,s in sources.items()
               if s["kind"]=="judgment" and canonical(hint) in {canonical(x) for x in s["aliases"]}]
        if case["category"]=="citation_lookup":
            return exact[:k],"exact_identifier" if exact else "unresolved_identifier_abstain"
        if exact:
            return (exact+[sid for sid in rank if sid not in exact])[:k],"identifier_priority"
    return rank[:k],route

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split",choices=["dev","test"],required=True)
    parser.add_argument("--method",choices=["bm25","identifier_guard"],default="bm25")
    parser.add_argument("--k",type=int,default=3)
    parser.add_argument("--out",type=Path,required=True)
    args=parser.parse_args()
    sources,cases=load(args.split)
    engine=BM25(sources)
    write_jsonl(args.out,[engine.retrieve(c,args.method,args.k) for c in cases.values()])

if __name__=="__main__":
    main()
