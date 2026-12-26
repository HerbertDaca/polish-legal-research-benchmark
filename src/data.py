from pathlib import Path
import json
from collections import Counter

ROOT=Path(__file__).resolve().parents[1]
VERDICTS=("SUPPORTED","CONTRADICTED","INSUFFICIENT")
SPLITS=("dev","test")

def read_jsonl(path):
    rows=[]
    for i,line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(),1):
        if line.strip():
            data=json.loads(line)
            if not isinstance(data,dict):
                raise ValueError(f"{path}:{i}: JSON object required")
            rows.append(data)
    return rows

def write_jsonl(path, rows):
    Path(path).parent.mkdir(parents=True,exist_ok=True)
    Path(path).write_text("".join(json.dumps(r,ensure_ascii=False,allow_nan=False)+"\n" for r in rows),encoding="utf-8")

def write_json(path, value):
    Path(path).parent.mkdir(parents=True,exist_ok=True)
    Path(path).write_text(json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False)+"\n",encoding="utf-8")

def index_unique(rows,key):
    result={}
    for row in rows:
        k=row.get(key)
        if not isinstance(k,str) or not k or k in result:
            raise ValueError(f"Missing/duplicate {key}: {k}")
        result[k]=row
    return result

def load(split,data_dir=ROOT/"data",with_gold=False):
    if split not in SPLITS: raise ValueError(f"Invalid split: {split}")
    sources=index_unique(read_jsonl(data_dir/"sources.jsonl"),"source_id")
    cases=index_unique(read_jsonl(data_dir/f"{split}_cases.jsonl"),"case_id")
    if any(c.get("split")!=split for c in cases.values()): raise ValueError("Wrong split")
    if not with_gold:
        return sources,cases
    gold=index_unique(read_jsonl(data_dir/f"{split}_gold.jsonl"),"case_id")
    if cases.keys()!=gold.keys(): raise ValueError("Case/gold IDs differ")
    for g in gold.values():
        if g["verdict"] not in VERDICTS: raise ValueError("Invalid gold verdict")
        if g["review_status"]!="provisional": raise ValueError("Expected draft labels")
        groups=g["required_source_groups"]
        if not isinstance(groups,list) or any(not x or not set(x)<=sources.keys() for x in groups):
            raise ValueError("Unresolved gold source")
    return sources,cases,gold

def validate(data_dir=ROOT/"data"):
    _,dev,gdev=load("dev",data_dir,True)
    _,test,gtest=load("test",data_dir,True)
    if dev.keys() & test.keys(): raise ValueError("Split leakage: IDs")
    if {r["family"] for r in dev.values()} & {r["family"] for r in test.values()}:
        raise ValueError("Split leakage: topic family")
    if len(dev)!=20 or len(test)!=30: raise ValueError("Unexpected split sizes")
    return {"dev":len(dev),"test":len(test),"labels":dict(Counter(g["verdict"] for g in [*gdev.values(),*gtest.values()]))}

if __name__=="__main__":
    print(json.dumps(validate(),ensure_ascii=False,indent=2))
