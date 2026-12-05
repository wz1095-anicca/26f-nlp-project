import unittest
from passages import Document
from reading import Budget, BudgetError, divide, pack_notes, rag, source_parts


class GenericPipelines(unittest.TestCase):
    def test_reader_can_follow_a_reference_and_use_offset(self):
        doc = Document(["See second page", "label " + "evidence " * 90, "other"])
        trace, received = {}, []
        def ask(tag, message):
            received.append(message)
            if tag == "read-00":
                return {"tool":"read_page","argument":"1","notes":""}
            if tag == "read-01":
                self.assertIn("See second page", message)
                return {"tool":"read_page","argument":"2","notes":"Follow page 2"}
            if tag == "read-02":
                self.assertIn("label", message)
                return {"tool":"read_offset","argument":str(doc.page_starts[1]+12),"notes":"Saw label"}
            self.assertIn("Saw label", message)
            return {"answer":{"nested":["x"]}}
        value = rag(doc, None, "task", ask, Budget(1400), 4, trace)
        self.assertEqual(value, {"nested":["x"]})
        self.assertEqual(len(trace["lookups"]), 3)
        self.assertLessEqual(max(map(len, received)), 1400)

    def test_exhaustion_is_separate_from_a_reader_abstention(self):
        doc = Document(["sample"])
        with self.assertRaisesRegex(BudgetError, "another lookup"):
            rag(doc, None, "task", lambda *_: {"tool":"read_page","argument":"1","notes":""},
                Budget(2000), 1, {})

    def test_map_coverage_and_recursive_supervisor_budget(self):
        doc = Document(["evidence " * 900, "continuation " * 140])
        cfg = Budget(850)
        spans = list(source_parts(doc, "prefix", cfg, 10))
        self.assertEqual(spans[0].start, 0)
        self.assertEqual(spans[-1].end,len(doc.text))
        self.assertTrue(all(a.end >= b.start for a,b in zip(spans,spans[1:])))
        trace, sizes = {}, []
        def ask(tag, message):
            sizes.append(len(message))
            if tag.startswith("map-"): return {"notes":"e" * 215}
            if tag.startswith("collapse-"): return {"notes":"c" * 52}
            return {"answer":{"id":"x","related":[1,2]}}
        result = divide(doc, "task", ask, cfg, 16, 2, trace)
        self.assertGreaterEqual(len(trace["collapse_groups"]), 2)
        self.assertEqual(result["related"], [1,2])
        self.assertLessEqual(max(sizes),cfg.size)
        groups = pack_notes(["a"*1100], "prefix", cfg)
        self.assertEqual("".join(groups), "a"*1100)

    def test_uncompressible_records_fail_explicitly(self):
        def ask(tag, msg):
            return {"notes": "x"*700} if tag.startswith("map") else {"notes":msg}
        with self.assertRaisesRegex(BudgetError, "no progress"):
            divide(Document(["abc " * 600]), "task", ask, Budget(850), 5, 1, {})


if __name__ == "__main__":
    unittest.main()

