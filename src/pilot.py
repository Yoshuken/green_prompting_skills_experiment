"""Entry points for the paired pilot."""

from src.experiment import execute as execute
from src.experiment import run_experiment
from src.experiment import schedule as schedule


def run_pilot(*, dry_run: bool = False) -> None:
    run_experiment("pilot", dry_run=dry_run)
