import unittest
from src.data import ROOT,load,read_jsonl
from src.retrieve import BM25,apply_identifier_guard,query_text,document_text
from src.vector import DenseIndex,unit_vector
from src.hybrid import HybridRetriever,reciprocal_rank_fusion
from src.compare_retrieval import ndcg_at_k,tune

class HybridTests(unittest.TestCase):
    def setUp(self):
        self.sources,self.cases=load("test")
    def test_cosine_not_magnitude(self):
        idx=DenseIndex(["a","b","c"],[[5,0],[1,1],[-4,0]])
        self.assertEqual([i for i,_ in idx.rank([10,0])],["a","b","c"])
        self.assertAlmostEqual(idx.rank([1,0])[0][1],1)
    def test_invalid_vectors(self):
        for v in ([0,0],[float("nan"),1],[]):
            with self.assertRaises(ValueError): unit_vector(v)
        with self.assertRaises(ValueError): DenseIndex(["a","b"],[[1],[1,2]])
        with self.assertRaises(ValueError): DenseIndex(["a"],[[1,2]]).rank([1])
    def test_rrf_formula_and_ties(self):
        r=dict(reciprocal_rank_fusion(["a","b"],["b","c"],10,2))
        self.assertAlmostEqual(r["b"],1/12+2/11)
        self.assertEqual([s for s,_ in reciprocal_rank_fusion(["b"],["a"],60,1)],["a","b"])
        with self.assertRaises(ValueError): reciprocal_rank_fusion(["a","a"],[])
        with self.assertRaises(ValueError): reciprocal_rank_fusion([],[],0)
    def test_guard_after_fusion_cannot_invent_identifier(self):
        engine=HybridRetriever(self.sources)
        fixture=([("EU520",2.0)],[("EU520",.99),("EU140",.9)])
        self.assertEqual(engine.retrieve(self.cases["E06"],"hybrid_identifier_guard",rankings=fixture)["retrieved_ids"],[])
        self.assertEqual(engine.retrieve(self.cases["E05"],"hybrid_identifier_guard",rankings=fixture)["retrieved_ids"],["EU520"])
        self.assertEqual(engine.retrieve(self.cases["E06"],"vector",rankings=fixture)["retrieved_ids"],["EU520","EU140"])
    def test_missing_dense_is_error(self):
        with self.assertRaises(ValueError): HybridRetriever(self.sources).retrieve(self.cases["E05"],"vector")
    def test_guard_unchanged(self):
        engine=BM25(self.sources)
        for c in self.cases.values():
            rank=[s for s,v in engine.rank(query_text(c)) if v>0]
            ids,route=apply_identifier_guard(c,self.sources,rank,3,"lexical")
            old=engine.retrieve(c,"identifier_guard")
            self.assertEqual((ids,route),(old["retrieved_ids"],old["route"]))
    def test_baselines_match_v03_saved_metrics(self):
        import json
        from src.metrics import retrieval_metrics
        for split in ("dev","test"):
            s,c,g=load(split,with_gold=True)
            for m in ("bm25","identifier_guard"):
                rows=[BM25(s).retrieve(x,m) for x in c.values()]
                actual=retrieval_metrics(c,g,rows,s,3)["overall"]
                old=json.loads((ROOT/"reports"/f"{split}_{m}_retrieval.json").read_text())["overall"]
                self.assertEqual(actual,old)
    def test_t01_review_only(self):
        r=next(r for r in read_jsonl(ROOT/"data/human_review_progress.jsonl") if r["case_id"]=="T01")
        self.assertEqual(r["reviewer_verdict"],"SUPPORTED")
        self.assertEqual(r["reviewer_pinpoint"],"art. 5 ust. 1")
        self.assertEqual(r["independent_source_signoff"],"pending")
        self.assertEqual(load("dev",with_gold=True)[2]["T01"]["review_status"],"provisional")
    def test_ndcg(self):
        self.assertEqual(ndcg_at_k(["a","b"],[["a"],["b"]],3),1)
        self.assertIsNone(ndcg_at_k(["a"],[],3))
        self.assertLess(ndcg_at_k(["x","a"],[["a"]],3),1)
    def test_fixture_tuning(self):
        s,c,g=load("dev",with_gold=True)
        engine=HybridRetriever(s)
        # Controlled fixture, not reported as an embedding-model experiment.
        ranks={cid:([],[(i,0.5) for i in sorted(s)]) for cid in c}
        selected,trials=tune(engine,c,g,s,ranks)
        self.assertEqual(len(trials),9)
        self.assertIn(selected,trials)
        self.assertEqual((selected["constant"],selected["dense_weight"]),(60,1.0))

if __name__=="__main__": unittest.main()
