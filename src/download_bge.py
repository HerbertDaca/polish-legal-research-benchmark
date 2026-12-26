"""Download the pinned official public ONNX artifacts (about 2.3 GB)."""
import argparse
from pathlib import Path
from urllib.request import urlopen
import shutil
from .vector import MODEL_ID,REVISION,MODEL_FILES

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--model-dir",type=Path,required=True)
    a=p.parse_args()
    a.model_dir.mkdir(parents=True,exist_ok=True)
    for f in MODEL_FILES:
        path=a.model_dir/f
        tmp=path.with_suffix(path.suffix+".part")
        url=f"https://huggingface.co/{MODEL_ID}/resolve/{REVISION}/onnx/{f}"
        print(f"Downloading {f}",flush=True)
        with urlopen(url,timeout=120) as response,tmp.open("wb") as out:
            shutil.copyfileobj(response,out,length=1024*1024)
        tmp.replace(path)

if __name__=="__main__": main()
