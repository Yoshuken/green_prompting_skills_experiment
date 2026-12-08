"""Experiment scoring with exact JSON checks or a blinded pair of responses."""

import json
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

from src.clients.gemini_client import GeminiClient
from src.constants import JUDGE_MODEL
from src.ecologits_runner import EcoLogitsRunner, save_json


def grade_exact(run: dict, task: dict, grade_path: Path) -> dict:
    if grade_path.exists():
        return json.loads(grade_path.read_text())

    try:
        answer = json.loads(run["output_text"] or "")
    except json.JSONDecodeError:
        correct = False
    else:
        expected = task["expected"]
        if isinstance(answer, dict):
            for field in task.get("number_fields", []):
                value = answer.get(field)
                # Match 17 and 17.0 only on fields that allow either numeric form.
                if type(value) in (int, float) and value == expected[field]:
                    answer[field] = expected[field]
        correct = json.dumps(answer, sort_keys=True) == json.dumps(expected, sort_keys=True)
    result = {"run_id": run["run_id"], "method": "exact_json", "status": "graded", "score": int(correct)}
    save_json(grade_path, result)
    return result


def grade_pair(
    pair: list[tuple[dict, Path]], task: dict, instructions: str, grades_dir: Path, *, phase: str = "pilot"
) -> list[dict]:
    grade_paths = [grades_dir / path.name for _, path in pair]
    saved_grades = [json.loads(path.read_text()) if path.is_file() else {"judge_round": 0} for path in grade_paths]
    pending = [grade for grade in saved_grades if grade.get("status") != "graded"]
    if not pending:
        return saved_grades

    # The shuffled schedule gives each answer a stable A or B label on resume.
    (run_a, _), (run_b, _) = pair
    call_key = f"{phase}/judge/{run_a['run_id']}/{run_b['run_id']}"
    # A missing grade can be recovered from its saved call after an interrupted write.
    previous_grade = min(pending, key=lambda grade: grade.get("judge_round", 1))
    judge_metadata = {"role": "judge"}
    judge_round = previous_grade.get("judge_round", 1) + 1
    if judge_round > 1:
        call_key += f"/{judge_round}"
        judge_metadata["previous_judge_call"] = previous_grade["judge_call"]
        previous_call = json.loads((grades_dir / previous_grade["judge_call"]).read_text())
        prompt = previous_call["input_text"]
        instructions = previous_call["skill"]
    else:
        prompt = json.dumps(
            {
                "task": task["prompt"],
                "acceptance_criteria": task["acceptance_criteria"],
                "reference": task.get("reference"),
                "skill_rubric": task["rubric"],
                "response_a": run_a["output_text"] or "",
                "response_b": run_b["output_text"] or "",
            },
            ensure_ascii=False,
        )
    call_id = str(uuid5(NAMESPACE_URL, call_key))
    judge = EcoLogitsRunner(GeminiClient(JUDGE_MODEL), grades_dir / "calls")
    call_path = judge.run_or_load(prompt, run_id=call_id, skill=instructions, experiment=judge_metadata)
    call = json.loads(call_path.read_text())

    try:
        verdict = json.loads(call["output_text"] or "")
    except json.JSONDecodeError:
        verdict = None

    results = []
    for label, (run, path), saved in zip(("A", "B"), pair, saved_grades, strict=True):
        if saved.get("status") == "graded":
            results.append(saved)
            continue
        result = {
            "run_id": run["run_id"],
            "method": "blinded_judge",
            "model": JUDGE_MODEL,
            "judge_call": f"calls/{call_path.name}",
            "judge_round": judge_round,
            "response_label": label,
            "status": "judge_failed" if call["status"] == "failed" else "invalid_verdict",
            "score": None,
        }
        response = verdict.get(label) if isinstance(verdict, dict) else None
        if isinstance(response, dict):
            scores = {key: response.get(key) for key in ("requirements", "correctness", "quality")}
            reason = response.get("reason")
            valid_scores = all(type(value) is int and value in range(3) for value in scores.values())
            if valid_scores and isinstance(reason, str) and reason.strip():
                # Six points possible. Keep the overall score on the same scale as exact grading.
                result.update(status="graded", score=sum(scores.values()) / 6, **scores, reason=reason)
        save_json(grades_dir / path.name, result)
        results.append(result)
    return results
