"""Reproduce the v0.4 four-way retrieval experiment with dev-only RRF tuning."""
import argparse
import csv
import hashlib
import itertools
import math
import platform
import time
from pathlib import Path
from .data import ROOT,load,write_json,write_jsonl,validate
from .retrieve import query_text
from .hybrid import HybridRetriever,METHODS
from .vector import BGEEncoder,MODEL_ID,REVISION,MODEL_FILES,MAX_LENGTH
from .metrics import retrieval_metrics,mean,groups_hit

K=3
GRID=tuple(itertools.product((1,10,60),(0.5,1.0,2.0)))

def ndcg_at_k(ranked,groups,k):
    """Binary document relevance (union of acceptable source IDs)."""
    if not groups: return None
    relevant=set().union(*map(set,groups))
    dcg=sum(1/math.log2(i+1) for i,sid in enumerate(ranked[:k],1) if sid in relevant)
    ideal=sum(1/math.log2(i+1) for i in range(1,min(k,len(relevant))+1))
    return dcg/ideal

def evaluate(cases,gold,source,rows,k=K):
    report=retrieval_metrics(cases,gold,rows,source,k)
    predictions={r["case_id"]:r for r in rows}
    for d in report["cases"]:
        cid=d["case_id"]
        d["ndcg_at_k"]=ndcg_at_k(predictions[cid]["retrieved_ids"],gold[cid]["required_source_groups"],k)
    report["overall"]["ndcg_at_k"]=mean([d["ndcg_at_k"] for d in report["cases"]])
    for cat,v in report["by_category"].items():
        v["ndcg_at_k"]=mean([d["ndcg_at_k"] for d in report["cases"] if d["category"]==cat])
    report["author_review_status"]="partial_11_of_50; independent_signoff_0_of_50"
    return report

def rows_for(engine,cases,rankings,method,constant=60,weight=1):
    return [engine.retrieve(c,method,K,rankings[cid],constant,weight) for cid,c in cases.items()]

def tune(engine,cases,gold,source,rankings):
    """This function sees the development split only; prefer default on exact tie."""
    trials=[]
    for constant,weight in GRID:
        rows=rows_for(engine,cases,rankings,"hybrid_identifier_guard",constant,weight)
        o=evaluate(cases,gold,source,rows)["overall"]
        trials.append({"constant":constant,"dense_weight":weight,
                       **{k:o[k] for k in ("recall_at_k","mrr_at_k","ndcg_at_k","unresolved_return_rate")}})
    def objective(t):
        return (round(t["recall_at_k"],12),round(t["mrr_at_k"],12),round(t["ndcg_at_k"],12),
                -t["unresolved_return_rate"],-abs(math.log2(t["dense_weight"])),
                -abs(t["constant"]-60))
    return max(trials,key=objective),trials

def rank_cases(encoder,engine,cases,batch):
    vectors=encoder.encode([query_text(c) for c in cases.values()],batch)
    return {cid:engine.rankings(c,v) for (cid,c),v in zip(cases.items(),vectors)}

def hash_file(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""): h.update(chunk)
    return h.hexdigest()

def write_csv(path,rows):
    with path.open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)

def error_rows(cases,gold,methods):
    out=[]
    base={r["case_id"]:r for r in methods["bm25"]}
    for method,rows in methods.items():
        for r in rows:
            cid=r["case_id"]; ids=r["retrieved_ids"]; groups=gold[cid]["required_source_groups"]
            rel=set().union(*map(set,groups)) if groups else set()
            missed=[g for g,hit in zip(groups,groups_hit(ids,groups)) if not hit]
            base_hits=sum(groups_hit(base[cid]["retrieved_ids"],groups))
            current_hits=len(groups)-len(missed)
            out.append({"method":method,"case_id":cid,"category":cases[cid]["category"],
                        "route":r["route"],"retrieved_ids":";".join(ids),
                        "missing_groups":" | ".join("/".join(g) for g in missed),
                        "outside_provisional_gold":";".join(s for s in ids if s not in rel),
                        "unresolved_return":int(not groups and bool(ids)),
                        "recall_change_vs_bm25":(current_hits-base_hits)/len(groups) if groups else "",
                        "failure_type":"unresolved_candidate" if not groups and ids else
                         "missing_required_group" if missed else "none"})
    return out

def plot(path,summary):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    rows=[r for r in summary if r["split"]=="test"]
    names=["BM25","BM25 + guard","BGE-M3","RRF + guard"]
    fig,axes=plt.subplots(1,2,figsize=(12,5.1),gridspec_kw={"width_ratios":[2.4,1]})
    colors=["#59728b","#16857f","#c08545","#4e568a"]
    metrics=[("recall_at_k","Recall@3"),("precision_at_k","Precision@3"),("mrr_at_k","MRR@3"),("ndcg_at_k","nDCG@3")]
    for j,r in enumerate(rows):
        vals=[100*r[m] for m,_ in metrics]
        x=[i+(j-1.5)*.19 for i in range(len(metrics))]
        bars=axes[0].bar(x,vals,width=.18,color=colors[j],label=names[j])
        axes[0].bar_label(bars,fmt="%.0f",fontsize=8,padding=2)
    axes[0].set_xticks(range(len(metrics)),[label for _,label in metrics])
    axes[0].set_ylim(0,110); axes[0].set_ylabel("Score (%)"); fig.legend(*axes[0].get_legend_handles_labels(),loc="upper center",bbox_to_anchor=(.5,.91),ncol=4,fontsize=10,frameon=False)
    axes[0].set_title("27 source-target cases",loc="left",fontweight="bold")
    bars=axes[1].bar(range(4),[100*r["unresolved_return_rate"] for r in rows],color=colors)
    axes[1].bar_label(bars,fmt="%.0f%%",padding=3,fontsize=9)
    axes[1].set_xticks(range(4),["BM25","BM25+G","BGE-M3","RRF+G"],rotation=25,ha="right")
    axes[1].set_ylim(0,115); axes[1].set_title("3 unresolved IDs",loc="left",fontweight="bold"); axes[1].set_ylabel("Incorrect candidate return (%)")
    for ax in axes:
        ax.grid(axis="y",alpha=.22); ax.set_axisbelow(True); ax.spines[["top","right"]].set_visible(False)
    fig.suptitle("Polish Legal Research Benchmark | Retrieval comparison",fontsize=16,fontweight="bold",y=.98)
    fig.text(.06,.018,"Public test split • k=3 • provisional gold • 11/50 author-reviewed; no independent sign-off",fontsize=10,color="#495565")
    fig.tight_layout(rect=(0,.06,1,.82)); fig.savefig(path,dpi=180); plt.close(fig)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--model-dir",type=Path,required=True)
    p.add_argument("--out",type=Path,default=ROOT/"local_runs"/"retrieval_v04")
    p.add_argument("--threads",type=int,default=4)
    p.add_argument("--batch-size",type=int,default=4)
    a=p.parse_args()
    # Do not silently overwrite the previous experiment or mix its files.
    a.out.mkdir(parents=True,exist_ok=True)
    if any(a.out.iterdir()): p.error("--out must be empty")
    t0=time.perf_counter()
    # Read only dev cases and gold before selecting parameters.
    sources,dev,dgold=load("dev",with_gold=True)
    encoder=BGEEncoder(a.model_dir,a.threads)
    print("BGE-M3 loaded; encoding corpus",flush=True)
    t=time.perf_counter()
    index=encoder.index(sources,a.batch_size)
    engine=HybridRetriever(sources,index)
    print("Encoding development cases",flush=True)
    d_rank=rank_cases(encoder,engine,dev,a.batch_size)
    selected,trials=tune(engine,dev,dgold,sources,d_rank)
    write_json(a.out/"dev_tuning.json",{"primary":"recall_at_3","tie_breakers":["MRR@3","nDCG@3","lower unresolved return","weight closest to 1","constant closest to 60"],"selected":selected,"trials":trials})
    print("Frozen parameters:",selected,flush=True)
    # Test labels are not loaded until after parameter selection is written.
    _,test,tgold=load("test",with_gold=True)
    validate()
    print("Encoding test cases",flush=True)
    t_rank=rank_cases(encoder,engine,test,a.batch_size)
    summary=[]
    for split,cases,gold,ranks in (("dev",dev,dgold,d_rank),("test",test,tgold,t_rank)):
        methods={}
        write_jsonl(a.out/f"{split}_full_rankings.jsonl",[{"case_id":cid,"bm25":r[0],"dense_cosine":r[1]} for cid,r in ranks.items()])
        for method in METHODS:
            rows=rows_for(engine,cases,ranks,method,selected["constant"],selected["dense_weight"])
            methods[method]=rows
            report=evaluate(cases,gold,sources,rows)
            write_jsonl(a.out/f"{split}_{method}_predictions.jsonl",rows)
            write_json(a.out/f"{split}_{method}_metrics.json",report)
            summary.append({"split":split,"method":method,**report["overall"]})
        write_csv(a.out/f"{split}_error_analysis.csv",error_rows(cases,gold,methods))
    write_csv(a.out/"summary.csv",summary)
    plot(a.out/"retrieval_comparison.png",summary)
    import numpy,onnxruntime,tokenizers,matplotlib
    write_json(a.out/"manifest.json",{"status":"completed","model":MODEL_ID,"revision":REVISION,
        "backend":"official ONNX FP32 CPU, token_embeddings[:,0,:] L2-normalized; cosine",
        "model_files_sha256":{f:hash_file(a.model_dir/f) for f in MODEL_FILES},
        "data_sha256":{p.name:hash_file(p) for p in sorted((ROOT/"data").glob("*.jsonl"))},
        "dimension":index.dimension,"max_length":MAX_LENGTH,"batch_size":a.batch_size,
        "threads":a.threads,"k":K,"source_count":len(sources),"dev_count":len(dev),"test_count":len(test),
        "rrf":selected,"candidate_depth":"all 25 dense; positive-score BM25 candidates",
        "python":platform.python_version(),"numpy":numpy.__version__,"onnxruntime":onnxruntime.__version__,"tokenizers":tokenizers.__version__,"matplotlib":matplotlib.__version__,
        "elapsed_seconds":round(time.perf_counter()-t0,3),"post_load_seconds":round(time.perf_counter()-t,3),
        "gold_status":"provisional; 11 author verdicts, including ten on v0.2; zero independent sign-offs",
        "limitations":"Public test split, small editorial source-card corpus, pretrained encoder (not fine-tuned), retrieval only."})
    print("Completed:",a.out,flush=True)

if __name__=="__main__":
    main()
