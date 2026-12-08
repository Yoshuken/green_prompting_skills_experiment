import argparse
import json
from pathlib import Path

from src.config import ROOT_DIR, read_skill
from src.ecologits_runner import CLIENTS, EcoLogitsRunner
from src.experiment import run_experiment


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the main study, the pilot or one JSON task.")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--pilot", dest="phase", action="store_const", const="pilot", help="Run the paired pilot")
    mode.add_argument("--main", dest="phase", action="store_const", const="main", help="Run the full experiment")
    mode.add_argument("input_file", nargs="?", type=Path, help="Run one JSON task")
    parser.add_argument("--dry-run", action="store_true", help="Preview the selected schedule")
    args = parser.parse_args()

    if args.phase:
        run_experiment(args.phase, dry_run=args.dry_run)
        return
    if args.dry_run:
        parser.error("--dry-run requires --pilot or --main")

    task = json.loads(args.input_file.read_text(encoding="utf-8"))
    if "skill_file" in task:
        if "skill" in task:
            parser.error("Choose either skill_file or inline skill text")
        skill = read_skill(args.input_file.parent / task["skill_file"])
    else:
        skill = task["skill"]

    client = CLIENTS[task["model"]]()
    runner = EcoLogitsRunner(client, ROOT_DIR / "results" / "standalone" / "runs")
    run = runner.run(task["prompt"], skill=skill, task=task.get("task"))
    print(run["output_text"] or "")


if __name__ == "__main__":
    main()
