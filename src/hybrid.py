"""Rank-based fusion; no gold labels enter the retrieval stage."""
import math
from .retrieve import BM25, query_text, apply_identifier_guard

METHODS=("bm25","identifier_guard","vector","hybrid_identifier_guard")

def reciprocal_rank_fusion(lexical,dense,constant=60,dense_weight=1.0):
    """Sum 1/(constant+rank) and dense_weight/(constant+rank). Ranks start at 1."""
    if constant<1 or not math.isfinite(constant) or dense_weight<=0 or not math.isfinite(dense_weight):
        raise ValueError("Invalid RRF hyperparameters")
    scores={}
    for ranking,weight in ((lexical,1.0),(dense,dense_weight)):
        if len(set(ranking))!=len(ranking):
            raise ValueError("Duplicate ranked ID")
        for i,sid in enumerate(ranking,1):
            scores[sid]=scores.get(sid,0.0)+weight/(constant+i)
    return sorted(scores.items(),key=lambda x:(-x[1],x[0]))

class HybridRetriever:
    def __init__(self,sources,dense_index=None):
        self.sources=sources
        self.bm25=BM25(sources)
        self.dense_index=dense_index

    def rankings(self,case,query_vector=None):
        lexical=self.bm25.rank(query_text(case))
        lexical=[(sid,score) for sid,score in lexical if score>0]
        dense=self.dense_index.rank(query_vector) if query_vector is not None else []
        return lexical,dense

    def retrieve(self,case,method,k=3,rankings=None,constant=60,dense_weight=1.0):
        if k<1: raise ValueError("k must be positive")
        if method in ("bm25","identifier_guard"):
            return self.bm25.retrieve(case,method,k)
        if method not in METHODS: raise ValueError("Unknown method")
        if rankings is None or not rankings[1]:
            raise ValueError("Dense ranking unavailable; no fallback performed")
        lexical,dense=rankings
        route="dense_cosine"
        rank=[sid for sid,_ in dense]
        if method=="hybrid_identifier_guard":
            rank=[sid for sid,_ in reciprocal_rank_fusion([s for s,_ in lexical],rank,constant,dense_weight)]
            rank,route=apply_identifier_guard(case,self.sources,rank,k,"hybrid_rrf")
        return {"case_id":case["case_id"],"status":"completed","retrieved_ids":rank[:k],"route":route}
