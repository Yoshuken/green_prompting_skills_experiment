import json
from pathlib import Path
from unittest.mock import Mock
from uuid import uuid4

import pytest

from src.clients.gemini_client import GeminiClient
from src.clients.result import ModelResult
from src.ecologits_runner import CLIENTS, EcoLogits, EcoLogitsRunner
from src.experiment import execute, schedule
from src.grading import grade_pair


@pytest.fixture(autouse=True)
def mock_ecologits(monkeypatch):
    monkeypatch.setattr(EcoLogits, "init", Mock())


def test_pilot_saves_and_grades_an_answer(tmp_path, monkeypatch):
    plan = schedule("pilot")
    task = next(task for task in plan["tasks"] if "expected" in task)
    run = next(run for run in plan["runs"] if run["task_id"] == task["id"])
    plan["runs"] = [run]

    reply = ModelResult(output_text=json.dumps(task["expected"]), impacts={"usage": {"gwp": {"value": 0.01}}})
    generate = Mock(return_value=reply)
    monkeypatch.setattr(CLIENTS[run["model"]], "generate", generate)

    assert execute(plan, tmp_path) == 0
    skill = plan["skills"][task["skill_files"][run["condition"]]]
    generate.assert_called_once_with(task["prompt"], instructions=skill)
    (path,) = (tmp_path / "runs").glob("*.json")
    record = json.loads(path.read_text())
    grade = json.loads((tmp_path / "grades" / path.name).read_text())
    assert record["run_id"] == run["run_id"]
    assert record["operational_gwp_kgco2e"] == 0.01
    assert grade["score"] == 1


def test_runner_retries_failed_runs_and_skips_successful_ones(tmp_path):
    client = Mock(provider="openai", model="test-model")
    client.generate.side_effect = [TimeoutError(), ModelResult(output_text="Done")]
    runner = EcoLogitsRunner(client, tmp_path)
    options = dict(skill="Summarize", run_id=str(uuid4()), experiment={"condition": "standard"})

    failed = runner.run("Summarize this receipt", **options)
    assert failed["status"] == "failed"
    client.generate.assert_called_once()

    completed = runner.run("Summarize this receipt", **options)
    assert [attempt["status"] for attempt in completed["attempts"]] == ["failed", "succeeded"]
    assert runner.run("Summarize this receipt", **options) == completed
    assert client.generate.call_count == 2


def test_judge_regrades_an_invalid_verdict(tmp_path, monkeypatch):
    pair = [
        ({"run_id": "first", "output_text": "Answer one"}, Path("first.json")),
        ({"run_id": "second", "output_text": "Answer two"}, Path("second.json")),
    ]
    task = {"prompt": "Explain the trend", "acceptance_criteria": "Use the data", "rubric": "Clarity"}
    score = {"requirements": 2, "correctness": 2, "quality": 1, "reason": "Clear"}
    generate = Mock(
        side_effect=[
            ModelResult(output_text=json.dumps({"A": score})),
            ModelResult(output_text=json.dumps({"B": score})),
        ]
    )
    monkeypatch.setattr(GeminiClient, "generate", generate)

    first, second = grade_pair(pair, task, "Grade both answers", tmp_path)
    assert first["score"] == 5 / 6
    assert second["status"] == "invalid_verdict"

    saved, retried = grade_pair(pair, task, "Grade both answers", tmp_path)
    assert saved == first
    assert retried["status"] == "graded"
    assert retried["score"] == 5 / 6
    EcoLogits.init.assert_not_called()
    judge_call = json.loads((tmp_path / retried["judge_call"]).read_text())
    assert judge_call["missing_emissions_estimate"] is None
