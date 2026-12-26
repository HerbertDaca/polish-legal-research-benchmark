"""Plot category-level Recall@3 from actual saved test reports."""
import argparse
import json
from pathlib import Path
from .hybrid import METHODS

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--results",type=Path,required=True)
    a=p.parse_args()
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    reports=[json.loads((a.results/f"test_{m}_metrics.json").read_text()) for m in METHODS]
    categories=list(reports[0]["by_category"])
    labels={"application":"Application of law","claim_support":"Claim support","citation_lookup":"Citation lookup","temporal_law":"Temporal law","missing_information":"Missing information","false_premise":"False premise"}
    names=["BM25","BM25 + guard","BGE-M3","RRF + guard"]
    values=np.array([[r["by_category"][cat]["recall_at_k"]*100 if r["by_category"][cat]["recall_at_k"] is not None else np.nan for r in reports] for cat in categories])
    fig,ax=plt.subplots(figsize=(8,5.4))
    im=ax.imshow(values,vmin=0,vmax=100,cmap="YlGnBu",aspect="auto")
    ax.set_xticks(range(len(names)),names); ax.set_yticks(range(len(categories)),[f"{labels.get(c,c.replace('_',' ').title())} (n={reports[0]['by_category'][c]['positive_cases']})" for c in categories])
    for i in range(len(categories)):
        for j in range(len(names)):
            v=values[i,j]
            ax.text(j,i,"—" if np.isnan(v) else f"{v:.1f}%",ha="center",va="center",color="white" if v>65 else "#183143",fontweight="bold")
    ax.set_title("Recall@3 by legal task category",loc="left",fontweight="bold",fontsize=15,pad=14)
    fig.colorbar(im,ax=ax,label="Recall@3 (%)",shrink=.8)
    fig.text(.05,.025,"Public test split • provisional evidence groups • n = cases with expected sources",color="#475569",fontsize=9)
    fig.tight_layout(rect=(0,.06,1,1)); fig.savefig(a.results/"category_recall.png",dpi=180); plt.close(fig)
if __name__=="__main__": main()
