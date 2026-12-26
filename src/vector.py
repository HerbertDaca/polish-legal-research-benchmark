"""Dense retrieval with the official BAAI/bge-m3 ONNX export (CLS pooling).

No model download at import time. A model failure is an error, never a fallback
to lexical vectors or synthetic scores.
"""
import math
from pathlib import Path
from .retrieve import document_text

MODEL_ID = "BAAI/bge-m3"
REVISION = "5617a9f61b028005a4858fdac845db406aefb181"
MODEL_FILES = ("model.onnx", "model.onnx_data", "Constant_7_attr__value", "tokenizer.json")
MAX_LENGTH = 512

def unit_vector(values):
    values = tuple(float(v) for v in values)
    if not values or not all(math.isfinite(v) for v in values):
        raise ValueError("Embedding must be nonempty and finite")
    norm = math.sqrt(math.fsum(v*v for v in values))
    if not norm or not math.isfinite(norm):
        raise ValueError("Invalid embedding norm")
    return tuple(v/norm for v in values)

class DenseIndex:
    def __init__(self, source_ids, vectors):
        ids = list(source_ids)
        vectors = [unit_vector(v) for v in vectors]
        if not ids or len(ids) != len(vectors) or len(set(ids)) != len(ids):
            raise ValueError("Invalid corpus IDs or vector count")
        self.vectors = dict(zip(ids, vectors))
        self.dimension = len(vectors[0])
        if any(len(v)!=self.dimension for v in vectors):
            raise ValueError("Inconsistent vector dimensions")

    def rank(self, query_vector):
        q = unit_vector(query_vector)
        if len(q)!=self.dimension:
            raise ValueError("Query dimension mismatch")
        scores = [(sid, math.fsum(a*b for a,b in zip(q,v))) for sid,v in self.vectors.items()]
        return sorted(scores, key=lambda x:(-x[1],x[0]))

class BGEEncoder:
    """CPU inference, FP32 official ONNX, normalized first-token embeddings."""
    def __init__(self, model_dir, threads=4, max_length=MAX_LENGTH):
        import numpy as np
        import onnxruntime as ort
        ort.disable_telemetry_events()  # Local inference must not send telemetry.
        from tokenizers import Tokenizer
        self.np = np
        model_dir = Path(model_dir)
        for f in MODEL_FILES:
            if not (model_dir/f).is_file():
                raise FileNotFoundError(f"Missing official BGE-M3 artifact: {model_dir/f}")
        if threads<1 or not 2<=max_length<=8192:
            raise ValueError("Invalid threads or max_length")
        self.max_length = max_length
        self.tokenizer = Tokenizer.from_file(str(model_dir/"tokenizer.json"))
        self.tokenizer.enable_truncation(max_length=max_length)
        self.tokenizer.enable_padding(pad_id=1,pad_token="<pad>")
        options=ort.SessionOptions()
        options.intra_op_num_threads=threads
        options.inter_op_num_threads=1
        # Avoid a second large prepacked copy of all parameters.
        options.add_session_config_entry("session.disable_prepacking","1")
        self.session=ort.InferenceSession(str(model_dir/"model.onnx"),sess_options=options,
                                          providers=["CPUExecutionProvider"])
        if {i.name for i in self.session.get_inputs()}!={"input_ids","attention_mask"}:
            raise ValueError("Unexpected ONNX model inputs")
        if "token_embeddings" not in {o.name for o in self.session.get_outputs()}:
            raise ValueError("Unexpected ONNX model outputs")

    def encode(self,texts,batch_size=4):
        np=self.np
        if batch_size<1: raise ValueError("batch_size must be positive")
        texts=list(texts)
        vectors=[]
        for i in range(0,len(texts),batch_size):
            enc=self.tokenizer.encode_batch(texts[i:i+batch_size],add_special_tokens=True)
            feed={"input_ids":np.array([e.ids for e in enc],dtype=np.int64),
                  "attention_mask":np.array([e.attention_mask for e in enc],dtype=np.int64)}
            hidden=self.session.run(["token_embeddings"],feed)[0]
            cls=hidden[:,0,:]
            if cls.shape!=(len(enc),1024) or not np.isfinite(cls).all():
                raise ValueError("Unexpected BGE-M3 output shape or nonfinite values")
            vectors.extend(unit_vector(v) for v in cls)
        return vectors

    def index(self,sources,batch_size=4):
        return DenseIndex(sources,self.encode([document_text(s) for s in sources.values()],batch_size))
