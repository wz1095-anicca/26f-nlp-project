"""Offline integration checks. The judge fixture never invokes Codex."""
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from contextlib import ExitStack
from pathlib import Path
import tempfile
import asyncio
import unittest
from unittest.mock import patch

import grade_batch as grader

DATA = grader.SOURCE.parent / "dataset"


def forbid_live_calls():
    grader.silence_logs()
    def unexpected(*args, **kwargs):
        raise AssertionError("A deterministic test attempted to invoke a judge.")
    grader.headless.invoke = unexpected


class GraderTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.work = ExitStack()
        self.addCleanup(self.work.close)
        self.trace_count = 0
        self.response = {"reasoning": "Synthetic", "matches_summary": {"matched": 1, "missed_gold": 1, "spurious_pred": 1}}
        self.work.enter_context(patch.object(grader.headless, "invoke", self.invoke))

    def invoke(self, path, prompt):
        if path.exists():
            return grader.study.read(path)
        self.trace_count += 1
        trace = {"values": self.response}
        grader.study.write(path, trace)
        return trace

    def make(self, schema, field, gold, results, name="test"):
        path = self.root / "cases" / (name + ".json")
        case = {"pdf": "doc.pdf", "schema": "schema.json", "gold": "gold.json", "field": field}
        grader.study.write(path, case)
        (path.parent / "doc.pdf").write_bytes(b"synthetic")
        grader.study.write(path.parent / case["schema"], schema)
        grader.study.write(path.parent / case["gold"], gold)
        manifest = {"request": grader.study.case_request(path, case), "pdf_sha256": grader.study.sha(b"synthetic")}
        grader.study.write(self.root / name / "manifest.json", manifest)
        grader.study.write(self.root / name / "results.json", results)
        return path

    def grade(self, path):
        grader.grade_case(path)
        return grader.study.read(self.root / path.stem / "scores.json")

    def test_original_nested_reference_array_cache_and_concurrent_resume(self):
        case = "balance_sheet.total_assets"
        schema = grader.study.read(DATA / "finance/10kq/10kq-schema.json")
        gold = {"balance_sheet": {"total_assets": [{"value": 100}, {"value": 200}]}}
        answer = [{"value": 100}, {"value": 300}]
        results = {method: {"status": "ok", "answer": answer} for method in grader.METHODS}
        paths = [self.make(schema, case, gold, results, name=n) for n in ["a", "b"]]
        # Production uses one process per case. Test the per-prompt file lock separately.
        config = grader.read_inputs(paths[0], grader.study.read(self.root / "a/manifest.json"))[2][3]
        def send(_):
            judge = grader.judge_transport(self.root / "judge", config, [])
            return asyncio.run(judge(messages=[{"content": "duplicate independent request"}]))
        with ThreadPoolExecutor(max_workers=3) as pool:
            responses = list(pool.map(send, range(6)))
        self.assertEqual(self.trace_count, 1)
        self.assertEqual(responses[0], responses[-1])
        for path in paths + paths:
            outcomes = self.grade(path)["outcomes"]
            for o in outcomes.values():
                self.assertEqual((o["score"], o["metric_id"], o["judge_counts_consistent"]), (.5, "array_llm", True))
        self.assertEqual(self.trace_count, 2)
        prompts = [grader.study.read(p)["prompt"] for p in (self.root / "judge/requests").glob("*.json")]
        self.assertTrue(any("number_tolerance" in p and "string_case_insensitive" in p for p in prompts))

    def test_parallel_workers_can_finish_the_same_case(self):
        schema = {"type": "object", "properties": {"n": {"type": "integer", "evaluation_config": "integer_exact"}}}
        path = self.make(schema, "n", {"n": 3}, {"full": {"status": "ok", "answer": 3}})
        with ProcessPoolExecutor(max_workers=2, initializer=forbid_live_calls) as pool:
            done = list(pool.map(grader.grade_case, [path, path]))
        self.assertEqual(done[0], done[1])
        row = grader.study.read(self.root / path.stem / "scores.json")
        self.assertEqual(row["outcomes"]["full"]["score"], 1)

    def test_bare_skills_anyof(self):
        schema = grader.study.read(DATA / "hiring/resume/resume-schema.json")
        path = self.make(schema, "skills", {"skills": {"coding": ["a", "b"]}}, {
            "full": {"status": "ok", "answer": ["a", "c"]},
            "rag": {"status": "ok", "answer": 42},
            "divide": {"status": "failed", "reason": "budget"},
        })
        row = self.grade(path)
        self.assertEqual(row["metric_config"]["metrics"][0]["metric_id"], "array_llm")
        self.assertEqual(row["outcomes"]["full"]["score"], .5)
        self.assertEqual(row["outcomes"]["rag"]["status"], "invalid_prediction_type")
        self.assertEqual(row["outcomes"]["divide"]["status"], "no_submission")
        self.assertEqual(self.trace_count, 1)

    def test_config_dict_and_missing_null_types(self):
        schema = {"type": "object", "properties": {"n": {"type": "number", "evaluation_config": {
            "metrics": [{"metric_id": "number_tolerance", "params": {"tolerance": .1}}]}}}}
        results = {"full": {"status": "ok", "answer": 100.05}, "divide": {"status": "ok", "answer": None}}
        path = self.make(schema, "n", {"n": 100}, results)
        outcomes = self.grade(path)["outcomes"]
        self.assertEqual(outcomes["full"]["score"], 1)
        self.assertEqual(outcomes["divide"]["reason"], "extracted_missing")
        self.assertEqual(outcomes["divide"]["submission"], "abstention")
        self.assertNotIn("score", outcomes["rag"])
        grader.study.write(path.parent / "gold.json", {})
        row = self.grade(path)
        self.assertFalse(row["gold_present"])
        self.assertEqual(row["outcomes"]["full"]["status"], "gold_missing")
        self.assertNotIn("score", row["outcomes"]["full"])
        grader.study.write(path.parent / "gold.json", {"n": False})
        self.assertEqual(self.grade(path)["benchmark_status"], "invalid_gold_type")
        schema["properties"]["n"]["nullable"] = True
        path = self.make(schema, "n", {"n": None}, results)
        self.assertEqual(self.grade(path)["outcomes"]["divide"]["reason"], "both_null")
        self.assertEqual(self.trace_count, 0)

    def test_unsupported_union_bad_judge_and_manifest(self):
        schema = {"type": "object", "properties": {"x": {"anyOf": [{"type": "number"}, {"type": "string"}]}}}
        results = {"full": {"status": "ok", "answer": "b"}}
        path = self.make(schema, "x", {"x": "a"}, results)
        self.assertEqual(self.grade(path)["outcomes"]["full"]["status"], "unsupported_anyof")
        schema["properties"]["x"]["evaluation_config"] = "string_semantic"
        path = self.make(schema, "x", {"x": "a"}, results)
        self.response = {"invalid": True}
        outcome = self.grade(path)["outcomes"]["full"]
        self.assertEqual(outcome["status"], "evaluator_error")
        self.assertNotIn("score", outcome)
        self.assertEqual(len(list((self.root / "judge/calls").glob("*.invalid-*.json"))), 1)
        self.response = {"score": .6, "reasoning": "Synthetic"}
        self.assertEqual(self.grade(path)["outcomes"]["full"]["score"], .6)
        (path.parent / "doc.pdf").write_bytes(b"changed")
        self.assertEqual(self.grade(path)["benchmark_status"], "input_error")


if __name__ == "__main__":
    grader.logger.remove()
    unittest.main()
