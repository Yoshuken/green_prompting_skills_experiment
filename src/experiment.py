"""Schedule, run and grade the paired pilot and main study."""

import json
import random
from collections import Counter
from itertools import product
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

from src.config import ROOT_DIR, read_skill
from src.constants import (
    DEFAULT_ELECTRICITY_MIX_ZONE,
    DEFAULT_MAX_OUTPUT_TOKENS,
    JUDGE_MAX_OUTPUT_TOKENS,
    JUDGE_MODEL,
    MAIN_REPETITIONS,
    PILOT_REPETITIONS,
    RESULTS_FOLDERS,
    STUDY_SEED,
)
from src.ecologits_runner import CLIENTS, EcoLogitsRunner, save_json
from src.grading import grade_exact, grade_pair


def schedule(phase: str = "pilot") -> dict:
    """Build the reproducible schedule and snapshot its inputs."""

    task_file = ROOT_DIR / "experiment" / f"{phase}_tasks.json"
    tasks = json.loads(task_file.read_text())
    repetitions = MAIN_REPETITIONS if phase == "main" else PILOT_REPETITIONS
    if phase == "main":
        # Catch a missing or duplicated task before starting the paid study.
        counts = Counter(task["skill"] for task in tasks)
        if len(counts) != 5 or set(counts.values()) != {6}:
            raise ValueError("The main study needs six tasks for each of five skills")
        if len({task["id"] for task in tasks}) != 30 or len({task["prompt"] for task in tasks}) != 30:
            raise ValueError("Each main task needs a unique ID and prompt")
    skills = {}
    for task in tasks:
        for path in task["skill_files"].values():
            if path not in skills:
                skills[path] = read_skill(task_file.parent / path)

    rng = random.Random(STUDY_SEED)
    # Each task and model get one pair per repetition.
    pairs = list(product(tasks, CLIENTS, range(1, repetitions + 1)))
    rng.shuffle(pairs)
    scheduled_runs = []

    # get pairs of tasks and shuffle the order between green and standard
    for task, model, repetition in pairs:
        pair_id = f"{task['id']}/{model}/{repetition}"
        order = ["standard", "green"]
        rng.shuffle(order)
        for position, condition in enumerate(order, 1):
            # The same task, model, repetition and condition get the same ID on restart.
            run_id = str(uuid5(NAMESPACE_URL, f"{phase}/{STUDY_SEED}/{pair_id}/{condition}"))
            scheduled_runs.append(
                dict(
                    run_id=run_id,
                    task_id=task["id"],
                    model=model,
                    skill=task["skill"],
                    condition=condition,
                    pair_id=pair_id,
                    repetition=repetition,
                    position=position,
                )
            )
    evaluator_prompt = (task_file.parent / "evaluator_prompt.txt").read_text(encoding="utf-8")
    return dict(
        phase=phase,
        seed=STUDY_SEED,
        max_output_tokens=DEFAULT_MAX_OUTPUT_TOKENS,
        judge_max_output_tokens=JUDGE_MAX_OUTPUT_TOKENS,
        electricity_mix_zone=DEFAULT_ELECTRICITY_MIX_ZONE,
        judge_model=JUDGE_MODEL,
        tasks=tasks,
        skills=skills,
        evaluator_prompt=evaluator_prompt,
        runs=scheduled_runs,
    )


def execute(plan: dict, root: Path) -> int:
    """Run one pass and return how many runs need review."""

    phase = plan["phase"]

    manifest = root / "manifest.json"

    # Resume only if the saved runs belong to the same plan.
    if not manifest.exists():
        save_json(manifest, plan)
    else:
        saved = json.loads(manifest.read_text())
        saved.setdefault("phase", "pilot")
        if phase == "pilot" and "judge_max_output_tokens" not in saved:
            # The first pilot shared the task cap and embedded the inputs in the evaluator template.
            saved["judge_max_output_tokens"] = JUDGE_MAX_OUTPUT_TOKENS
            old_input_layout = (
                "ORIGINAL TASK:\n{{task}}\n\nACCEPTANCE CRITERIA:\n{{acceptance_criteria}}\n\n"
                "REFERENCE DATA (if available):\n{{reference}}\n\nSKILL-SPECIFIC QUALITY RUBRIC:\n{{skill_rubric}}\n\n"
                "RESPONSE A:\n{{response_a}}\n\nRESPONSE B:\n{{response_b}}\n\n"
            )
            saved["evaluator_prompt"] = saved["evaluator_prompt"].replace(old_input_layout, "", 1)
        if saved != plan:
            raise ValueError(f"Archive {root} before starting a changed {phase} experiment")

    if phase == "main":
        (root / "analysis").mkdir(exist_ok=True)

    tasks_by_id = {task["id"]: task for task in plan["tasks"]}
    failed = 0
    incomplete_pairs = set()
    # A run can need both grade and emissions review. Count it once.
    runs_needing_review = set()
    judge_pairs = {}

    # Reuse saved answers and try each unfinished run once.
    for row in plan["runs"]:
        run_id = row["run_id"]
        task = tasks_by_id[row["task_id"]]
        skill_path = task["skill_files"][row["condition"]]
        runner = EcoLogitsRunner(CLIENTS[row["model"]](), root / "runs")
        path = runner.run_or_load(
            task["prompt"],
            task=task["id"],
            run_id=run_id,
            skill=plan["skills"][skill_path],
            experiment=row,
        )
        run = json.loads(path.read_text())
        label = f"{row['pair_id']} {row['condition']} {run_id} {run['started_at']}"
        if run["status"] == "failed":
            print(label, "failed; grading skipped", flush=True)
            failed += 1
            incomplete_pairs.add(row["pair_id"])
            continue

        if run["missing_emissions_estimate"]:
            runs_needing_review.add(run_id)
        # Exact checks only need one answer. The evaluator prompt needs the pair.
        if "expected" in task:
            verdict = grade_exact(run, task, root / "grades" / path.name)
            print(label, run["status"], verdict["status"], flush=True)
        else:
            judge_pairs.setdefault(row["pair_id"], []).append((run, path))
            print(label, run["status"], flush=True)

    # Send a pair to the judge once both answers are available.
    for pair_id, pair in judge_pairs.items():
        first_run, _ = pair[0]
        if len(pair) == 1:
            runs_needing_review.add(first_run["run_id"])
            print(pair_id, "grading pending until both responses are available")
            continue
        verdicts = grade_pair(
            pair, tasks_by_id[first_run["task"]], plan["evaluator_prompt"], root / "grades", phase=phase
        )
        for verdict in verdicts:
            print(pair_id, verdict["run_id"], verdict["status"], flush=True)
            if verdict["status"] != "graded":
                runs_needing_review.add(verdict["run_id"])

    # Summarize the experiment and list pairs missing an answer.
    total = len(plan["runs"])
    print(f"{phase.title()} responses {total - failed}/{total} | Failed runs {failed} | "
          f"Incomplete pairs {len(incomplete_pairs)}")
    if runs_needing_review:
        print(f"Responses needing grade or emissions review: {len(runs_needing_review)}")
    for pair in sorted(incomplete_pairs):
        print(f"Missing response in {pair}")
    return failed + len(runs_needing_review)


def run_experiment(phase: str, *, dry_run: bool = False) -> None:
    plan = schedule(phase)
    if dry_run:
        print(json.dumps(plan, indent=2))
        return

    root = ROOT_DIR / "results" / RESULTS_FOLDERS[phase]
    incomplete = execute(plan, root)
    if incomplete:
        raise SystemExit(f"{incomplete} {phase} runs need review. See {root}")
