import json
from collections import Counter

import pytest

from src.experiment import schedule
from src.grading import grade_exact


def test_main_study_schedule():
    runs = schedule("main")["runs"]

    assert len(runs) == 900
    assert len({run["run_id"] for run in runs}) == 900

    repetitions = Counter((run["task_id"], run["model"], run["condition"]) for run in runs)
    assert all(count == 5 for count in repetitions.values())
    assert {run["condition"] for run in runs} == {"standard", "green"}


@pytest.mark.parametrize("median, count, score", [(17.0, 10, 1), (17.0, 10.0, 0), ("17", 10, 0)])
def test_handling_times_numeric_grading(tmp_path, median, count, score):
    task = next(task for task in schedule("main")["tasks"] if task["id"] == "main-handling-times")
    answer = {**task["expected"], "median_minutes": median, "valid_count": count}
    run = {"run_id": "test", "output_text": json.dumps(answer)}

    assert grade_exact(run, task, tmp_path / "grade.json")["score"] == score
