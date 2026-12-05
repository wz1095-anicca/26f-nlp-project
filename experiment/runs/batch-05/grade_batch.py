"""Grade completed batch-05 predictions with the vendored ExtractBench evaluator."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager
from dataclasses import asdict
import fcntl
import json
import os
from pathlib import Path
import sys
import time
from unittest.mock import patch

BATCH = Path(__file__).resolve().parent
EXPERIMENT = BATCH.parents[1]
SOURCE = EXPERIMENT.parent / "sources/extract-bench/src"
sys.path[:0] = [str(EXPERIMENT), str(SOURCE)]
os.environ.setdefault("LITELLM_LOCAL_MODEL_COST_MAP", "True")

import study
import headless
import litellm
from extract_bench.evaluation.metric_registry import global_metric_registry
from extract_bench.evaluation.reporting.outcome_stats import collect_outcome_stats
from extract_bench.evaluation.schema_config_helpers import get_evaluation_config
from extract_bench.evaluation.structured_evaluator import (
    AsyncEvaluationConfig, StructuredEvaluator, StructuredEvaluatorConfig,
)
from extract_bench.infra.construct_ast import construct_ast
from extract_bench.infra.ref_expander import expand_refs
from jsonschema import Draft202012Validator
from loguru import logger

METHODS = ("full", "rag", "divide")
MISSING = object()


@contextmanager
def locked(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a") as handle:
        fcntl.flock(handle, fcntl.LOCK_EX)
        yield


def resolve(node, root):
    seen = set()
    while "$ref" in node:
        ref = node["$ref"]
        if not ref.startswith("#/") or ref in seen:
            raise ValueError(f"Unsupported schema reference {ref!r}")
        seen.add(ref)
        node = root
        for part in ref[2:].split("/"):
            node = node[part.replace("~1", "/").replace("~0", "~")]
    return node


def project(root, parts):
    node = root
    for part in parts:
        node = resolve(node, root)["properties"][part]
    schema = {"type": "object", "properties": {parts[-1]: node}}
    if '"$ref"' in json.dumps(node):
        for name in ("$defs", "defs", "definitions"):
            if name in root:
                schema[name] = root[name]
    return schema, resolve(node, root)


def gold_at(doc, parts):
    for part in parts:
        if not isinstance(doc, dict) or part not in doc:
            return MISSING
        doc = doc[part]
    return doc


def matches_type(value, node, root):
    node = resolve(node, root)
    if value is None and node.get("nullable"):
        return True
    if "anyOf" in node:
        return any(matches_type(value, branch, root) for branch in node["anyOf"])
    types = node.get("type")
    if not types:
        return True
    return Draft202012Validator({"type": types}).is_valid(value)


def judge_transport(cache, metric_config, calls):
    metric = global_metric_registry.create_metric(metric_config.metric_id)

    async def judge(*, messages, **kwargs):
        prompt = "Evaluate directly. Do not use tools.\n" + "\n\n".join(m["content"] for m in messages)
        key = headless.digest(json.dumps([headless.MODEL, "low", prompt, None], ensure_ascii=False))
        calls.append(key)
        path = cache / "calls" / (key + ".json")
        with locked(cache / "locks" / key):
            study.write(cache / "requests" / (key + ".json"), {"prompt": prompt})
            trace = headless.invoke(path, prompt)
            content = json.dumps(trace["values"], ensure_ascii=False)
            params = metric_config.params or {}
            output_schema = params.get("structured_output_schema", metric.default_structured_output_schema)
            try:
                metric._parse_structured_output(content, output_schema)
            except ValueError:
                path.rename(path.with_suffix(f".invalid-{time.time_ns()}.json"))
                raise
        return {"choices": [{"message": {"content": content}}]}

    return judge


def score_answer(schema, key, node, metric_config, gold, answer, cache, calls):
    # Separate processes run cases concurrently. Each owns its LiteLLM transport.
    evaluator = StructuredEvaluator(StructuredEvaluatorConfig(
        metrics=[], async_config=AsyncEvaluationConfig(n_max_retries=1, metric_timeout_seconds=180),
    ))
    predicted = {key: answer} if answer is not None or matches_type(None, node, schema) else {}
    with patch.object(litellm, "acompletion", judge_transport(cache, metric_config, calls)):
        result = evaluator.evaluate(schema, {key: gold}, predicted)
    raw = result["results"].get("$.properties." + key, {}).get(metric_config.metric_id)
    if raw is None:
        status = "unsupported_anyof" if "anyOf" in node else "unsupported_metric"
        return {"status": status, "reason": "Evaluator returned no matching metric at the requested field."}
    details = raw.details or {}
    if details.get("reason") == "error" or "error" in details:
        return {"status": "evaluator_error", "reason": details.get("error"), "error_type": details.get("error_type")}
    _, outcomes = collect_outcome_stats({"$.properties." + key: {raw.metric_id: raw}}, result["schema"])
    scored = asdict(outcomes[0])
    counts = scored.get("array_breakdown")
    if counts and isinstance(gold, list) and isinstance(answer, list):
        scored["judge_counts_consistent"] = (
            counts["matched"] + counts["missed_gold"] == len(gold) and
            counts["matched"] + counts["spurious_pred"] == len(answer)
        )
    return {"status": "scored", **scored}


def read_inputs(case_path, manifest):
    case = study.read(case_path)
    if (study.case_request(case_path, case) != manifest["request"]
            or study.sha((case_path.parent / case["pdf"]).read_bytes()) != manifest["pdf_sha256"]):
        raise ValueError("Run manifest and original case do not match.")
    root = study.read(case_path.parent / case["schema"])
    parts = case["field"].split(".")
    schema, node = project(root.get("schema_definition", root), parts)
    gold_file = case_path.parent / case["gold"]
    gold = gold_at(study.read(gold_file), parts)
    record = {"field": case["field"], "gold_present": gold is not MISSING}
    if gold is MISSING:
        return record, {"status": "gold_missing", "reason": "Field path absent from the original gold."}, None
    record["gold"] = gold
    if not matches_type(gold, node, schema):
        return record, {"status": "invalid_gold_type", "reason": "Gold value has an incompatible field type."}, None
    resolved = expand_refs(construct_ast(schema)).properties[parts[-1]]
    config = get_evaluation_config(resolved)
    record["metric_config"] = config.model_dump(exclude_none=True)
    if len(config.metrics) != 1:
        status = "unsupported_anyof" if "anyOf" in node else "unsupported_metric"
        reason = f"Expected one field-level metric, found {len(config.metrics)}."
        return record, {"status": status, "reason": reason}, None
    return record, None, (schema, parts[-1], node, config.metrics[0], gold)


def grade_case(case_path):
    name = case_path.stem
    root = case_path.parent.parent
    folder = root / name
    if not (folder / "results.json").is_file():
        return name, "pending"
    with locked(folder / ".grade.lock"):
        results = study.read(folder / "results.json")
        record = {"case": name, "judge": headless.MODEL}
        try:
            inputs, issue, settings = read_inputs(case_path, study.read(folder / "manifest.json"))
            record.update(inputs)
        except Exception as exc:
            issue = {"status": "input_error", "reason": f"{type(exc).__name__}: {exc}"}
            settings = None
        record["benchmark_status"] = issue["status"] if issue else "ready"
        if issue:
            record["benchmark_reason"] = issue["reason"]
        outcomes = {}
        for method in METHODS:
            result = results.get(method) or {}
            calls = []
            if result.get("status") != "ok" or "answer" not in result:
                outcome = {"status": "no_submission", "reason": result.get("reason", "No completed answer.")}
                submission = "no_submission"
            else:
                answer = result["answer"]
                submission = "abstention" if answer is None else "submitted"
                if issue:
                    outcome = dict(issue)
                else:
                    schema, key, node, config, gold = settings
                    try:
                        if answer is not None and not matches_type(answer, node, schema):
                            outcome = {"status": "invalid_prediction_type", "reason": "Incompatible field type."}
                        else:
                            outcome = score_answer(schema, key, node, config, gold, answer, root / "judge", calls)
                    except Exception as exc:
                        outcome = {"status": "evaluator_error", "reason": f"{type(exc).__name__}: {exc}"}
            outcomes[method] = {**outcome, "submission": submission, "reader_status": result.get("status"),
                                "judge_calls": calls}
        record["outcomes"] = outcomes
        study.write(folder / "scores.json", record)
        return name, " ".join(f"{k}={v['status']}" for k, v in outcomes.items())


def silence_logs():
    logger.remove()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cases", nargs="*", help="Case IDs. Default: scan once for all completed cases.")
    parser.add_argument("--workers", type=int, default=1, help="Maximum concurrent cases.")
    args = parser.parse_args()
    if args.workers < 1:
        parser.error("--workers must be positive")
    selected = [BATCH / "cases" / (name + ".json") for name in args.cases]
    for path in selected:
        if not path.is_file() or path.parent != BATCH / "cases":
            parser.error(f"Unknown case {path.stem}")
    paths = selected or sorted((BATCH / "cases").glob("*.json"))
    paths = [p for p in paths if (BATCH / p.stem / "results.json").is_file() or selected]
    silence_logs()
    if args.workers == 1:
        for path in paths:
            print(*grade_case(path), flush=True)
    else:
        with ProcessPoolExecutor(max_workers=args.workers, initializer=silence_logs) as pool:
            for result in pool.map(grade_case, paths):
                print(*result, flush=True)


if __name__ == "__main__":
    main()
