"""Export one case (or a batch) and its closed reference corpus without gold labels."""
import argparse,json
from pathlib import Path
from .data import ROOT,load

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--split",choices=["dev","test"],required=True)
    p.add_argument("--case-id",help="One case; omit for all cases")
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    sources,cases=load(a.split)
    cases=[cases[a.case_id]] if a.case_id else list(cases.values())
    instruction=(ROOT/"prompts/research_task.md").read_text(encoding="utf-8")
    prompt=instruction+"\n\n## Corpus (JSON)\n\n"+json.dumps(list(sources.values()),ensure_ascii=False,indent=2)+"\n\n## Zadania (JSON)\n\n"+json.dumps(cases,ensure_ascii=False,indent=2)+"\n"
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(prompt,encoding="utf-8")

if __name__=="__main__":
    main()
