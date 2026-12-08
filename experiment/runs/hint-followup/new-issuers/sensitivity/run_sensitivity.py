from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import json
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
import run_new as runner
frozen=json.loads((HERE/"manifest.json").read_text())
for folder,key in [(HERE.parent,"original_input_hashes"),(HERE,"sensitivity_input_hashes")]:
    for name,wanted in frozen[key].items():
        assert hashlib.sha256((folder/name).read_bytes()).hexdigest()==wanted
runner.HERE=HERE
runner.design=json.loads((HERE/"questions.json").read_text())
if __name__=="__main__":
    with ThreadPoolExecutor(5) as pool:
        fs=[pool.submit(runner.run,arm,key) for key in runner.design for arm in frozen["arms"]]
        for f in as_completed(fs):
            print(*f.result(),flush=True)
