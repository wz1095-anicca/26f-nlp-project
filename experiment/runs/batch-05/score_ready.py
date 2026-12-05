"""Grade newly completed cases until every selected case is accounted for."""
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parent

def main():
    names=[r["case"] for r in json.loads((ROOT/"design.json").read_text())["cases"]]
    while True:
        history=[n for n in names if (ROOT/n/"scores.json").is_file()]
        if len(history)==len(names):
            print("Completed grades:",len(history),flush=True)
            return
        if (ROOT/"service-pause.json").exists() or (ROOT/"judge-pause.json").exists():
            print("Paused before starting more model-backed scoring.",flush=True)
            return
        ready=[n for n in names if n not in history and (ROOT/n/"results.json").is_file()]
        if not ready:
            time.sleep(12)
            continue
        group=ready[:12]
        p=subprocess.run([sys.executable,str(ROOT/"grade_batch.py"),"--workers","3",*group],
                         capture_output=True,text=True)
        print("scoring",len(history),group,"exit",p.returncode,(p.stdout+p.stderr)[-640:],flush=True)
        if p.returncode:
            raise SystemExit(p.returncode)
        for name in group:
            results=(ROOT/name/"scores.json").read_text().lower()
            if any(k in results for k in ["usage limit","usage_limit_reached","insufficient_quota","out of credits"]):
                (ROOT/"judge-pause.json").write_text(json.dumps({"case":name,"source":"scores.json"},indent=2))
                return

if __name__=="__main__":
    main()
