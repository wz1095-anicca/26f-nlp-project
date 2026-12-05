"""Apply the case's common instruction to all readers, keeping the baseline intact."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import study

if __name__ == "__main__":
    original_request = study.case_request

    def variant_request(path, case):
        return {**original_request(path, case), "instruction": case["reader_instruction"]}

    study.case_request = variant_request
    raise SystemExit(study.main())
