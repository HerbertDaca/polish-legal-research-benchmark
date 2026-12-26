import unittest
from src.data import validate,load,read_jsonl,ROOT
from src.retrieve import BM25
from src.metrics import retrieval_metrics,score_answers
from src.citation_model import predict
from src.assertion_score import evaluate

class Tests(unittest.TestCase):
    def setUp(self):
        self.sources,self.cases,self.gold=load("test",with_gold=True)

    def test_dataset(self):
        self.assertEqual(validate()["test"],30)
        self.assertEqual(len(self.sources),25)
        self.assertEqual(sum(validate()["labels"].values()),50)

    def test_pre_review_complete_and_pending(self):
        rows=read_jsonl(ROOT/"data"/"ground_truth_pre_review.jsonl")
        _,_,dev_gold=load("dev",with_gold=True)
        all_gold={**dev_gold,**self.gold}
        self.assertEqual(len(rows),50)
        self.assertEqual({r["case_id"] for r in rows},set(all_gold))
        for r in rows:
            self.assertEqual(r["proposed_verdict"],all_gold[r["case_id"]]["verdict"])
            self.assertEqual(r["human_review"]["decision"],"pending")

    def test_author_review_progress_separate_from_gold(self):
        rows=read_jsonl(ROOT/"data"/"human_review_progress.jsonl")
        _,dev,dev_gold=load("dev",with_gold=True)
        all_cases={**dev,**self.cases}
        all_gold={**dev_gold,**self.gold}
        self.assertEqual(len(rows),50)
        self.assertEqual({r["case_id"] for r in rows},set(all_cases))
        reviewed=[r for r in rows if r["reviewer_verdict"] is not None]
        initial={r["case_id"]:r for r in reviewed if r["reviewed_version"]=="0.2"}
        self.assertEqual(set(initial),{f"S{i:02}" for i in range(1,11)})
        for r in initial.values():
            self.assertEqual(r["reviewer_verdict"],all_gold[r["case_id"]]["verdict"])
            self.assertTrue(r["revised_in_v0_3"])
        for r in reviewed:
            self.assertIn(r["reviewer_verdict"],("SUPPORTED","CONTRADICTED","INSUFFICIENT"))
            self.assertIsNotNone(r["reviewed_version"])
        for r in rows:
            self.assertEqual(r["independent_source_signoff"],"pending")

    def test_claim_support_proposition_separate_from_authority(self):
        _,dev=load("dev")
        for r in [*dev.values(),*self.cases.values()]:
            if r["category"]=="claim_support":
                self.assertTrue(r["reference_hint"])
                self.assertNotIn(r["reference_hint"],r["claim_pl"])
        self.assertEqual(self.cases["S10"]["claim_pl"],
                         "Kara umowna za opóźnienie w zapłacie faktury jest dopuszczalna.")
        self.assertEqual(self.gold["S10"]["verdict"],"INSUFFICIENT")

    def test_guard_does_not_substitute_other_case(self):
        e=BM25(self.sources)
        self.assertEqual(e.retrieve(self.cases["E05"],"identifier_guard")["retrieved_ids"],["EU520"])
        self.assertEqual(e.retrieve(self.cases["E06"],"identifier_guard")["retrieved_ids"],[])

    def test_inference_without_answer_labels(self):
        for method in ("bm25","identifier_guard"):
            a=predict(self.cases,self.sources,method)
            self.assertEqual(len(a),30)
            self.assertEqual(sum(x["status"]=="completed" for x in a),6)

    def test_missing_is_unknown_not_incorrect(self):
        report,canonical=score_answers(self.cases,self.gold,[],self.sources,"dummy","1")
        self.assertEqual(report["overall"]["verdict_coverage"],0)
        self.assertIsNone(report["overall"]["accuracy"])
        self.assertEqual(evaluate(canonical)["critical_gate"],"INCONCLUSIVE")

    def test_unknown_reference_blocks(self):
        rows=[{"case_id":"E05","status":"completed","verdict":"SUPPORTED","citations":["NOT_IN_CORPUS"],"rationale_pl":"test fixture; intentionally invalid"}]
        report,canonical=score_answers(self.cases,self.gold,rows,self.sources,"fixture","1")
        self.assertEqual(report["overall"]["accuracy"],1)
        self.assertEqual(report["overall"]["unknown_catalog_citation_case_rate"],1)
        self.assertEqual(evaluate(canonical)["critical_gate"],"FAIL")

    def test_completed_requires_fields(self):
        with self.assertRaises(ValueError):
            score_answers(self.cases,self.gold,[{"case_id":"E05","status":"completed","verdict":"SUPPORTED"}],self.sources,"fixture","1")

    def test_completed_rejects_null_citations(self):
        with self.assertRaises(ValueError):
            score_answers(self.cases,self.gold,[{"case_id":"E05","status":"completed","verdict":"SUPPORTED","citations":None,"rationale_pl":"fixture"}],self.sources,"fixture","1")

    def test_duplicate_rows_rejected(self):
        row={"case_id":"E05","status":"not_run"}
        with self.assertRaises(ValueError):
            score_answers(self.cases,self.gold,[row,row],self.sources,"fixture","1")

    def test_extras_known_not_hallucination(self):
        rows=[{"case_id":"E05","status":"completed","verdict":"SUPPORTED","citations":["EU520","EU140"],"rationale_pl":"fixture"}]
        report,_=score_answers(self.cases,self.gold,rows,self.sources,"fixture","1")
        detail=next(d for d in report["cases"] if d["case_id"]=="E05")
        self.assertEqual(detail["unknown_catalog_sources"],[])
        self.assertEqual(detail["additional_known_sources_for_review"],["EU140"])

    def test_unresolved_metric_has_denominator(self):
        engine=BM25(self.sources)
        for method in ("bm25","identifier_guard"):
            rows=[engine.retrieve(c,method,k=3) for c in self.cases.values()]
            report=retrieval_metrics(self.cases,self.gold,rows,self.sources,3)
            self.assertEqual(report["overall"]["unresolved_cases"],3)
            self.assertEqual(report["overall"]["positive_cases"],27)
            if method=="identifier_guard":
                self.assertEqual(report["overall"]["unresolved_return_rate"],0)

    def test_provisional_is_not_production_pass(self):
        report,canonical=score_answers(self.cases,self.gold,predict(self.cases,self.sources,"identifier_guard"),self.sources,"guarded","1")
        self.assertEqual(report["overall"]["verdict_coverage"],.2)
        self.assertEqual(report["overall"]["accuracy"],1)
        self.assertEqual(evaluate(canonical)["critical_gate"],"INCONCLUSIVE")

if __name__=="__main__":
    unittest.main()
