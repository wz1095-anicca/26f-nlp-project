"""Run one official ExtractBench case into a fresh output directory."""
import argparse
from argparse import Namespace
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
BATCH = ROOT / "experiment/runs/batch-05"
sys.path.insert(0, str(BATCH))
import run_batch
import study


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path, help="Field case JSON pointing to a PDF, schema and gold.")
    parser.add_argument("--out", type=Path, required=True, help="A new directory for this run.")
    parser.add_argument("--prepare-only", action="store_true", help="Prepare text and search index with no model calls.")
    args = parser.parse_args()
    source = args.case.resolve(strict=True)
    case = json.loads(source.read_text())
    out = args.out.resolve()
    if out.is_relative_to(ROOT / "experiment/runs"):
        parser.error("Choose an output directory outside the frozen batches.")
    paths = {key: (source.parent / case[key]).resolve(strict=True) for key in ("pdf", "schema", "gold")}
    if out.exists():
        parser.error("The output directory already exists. Choose a fresh name.")
    out.mkdir(parents=True)
    (out / "cases").mkdir()
    casefile = out / "cases" / source.name
    case.update({key: os.path.relpath(path, casefile.parent) for key, path in paths.items()})
    casefile.write_text(json.dumps(case, indent=2) + "\n")
    # Use the archived OCR fallback that supplied the batch's five scan-only PDFs.
    study.Document.read = staticmethod(run_batch.read_pdf)
    folder = out / source.stem
    settings = Namespace(case=casefile, out=folder, input_budget=10000, tokenizer=None,
                         max_queries=8, overlap=150, workers=3, prepare_only=args.prepare_only)
    all_submitted = study.run_case(settings)
    if not args.prepare_only:
        from grade_batch import grade_case
        print(grade_case(casefile))
    print("Output:", folder)
    return 0 if all_submitted else 1


if __name__ == "__main__":
    raise SystemExit(main())
