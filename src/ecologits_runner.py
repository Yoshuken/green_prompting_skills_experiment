import json
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from importlib.metadata import version
from pathlib import Path
from tempfile import NamedTemporaryFile
from time import perf_counter
from typing import Any
from uuid import UUID, uuid4

import anthropic
import httpx
import openai
from ecologits import EcoLogits
from google.genai.errors import APIError as GoogleAPIError

from src.clients.anthropic_client import AnthropicClient
from src.clients.gemini_client import GeminiClient
from src.clients.openai_client import OpenAIClient
from src.clients.result import ModelResult
from src.constants import DEFAULT_ELECTRICITY_MIX_ZONE, JUDGE_MODEL, output_token_cap

CLIENTS = {
    GeminiClient.model: GeminiClient,
    OpenAIClient.model: OpenAIClient,
    AnthropicClient.model: AnthropicClient,
}


@dataclass
class EcoLogitsRunner:
    client: GeminiClient | OpenAIClient | AnthropicClient
    runs_dir: Path

    def run(self, input_text: str, skill: str, **options) -> dict[str, Any]:
        path = self.run_or_load(input_text, skill=skill, **options)
        return json.loads(path.read_text())

    def run_or_load(self, prompt: str, *, skill: str, task=None, run_id=None, experiment=None) -> Path:
        """Run the task or load the existing task."""
        # Set run ID. A new ID does not need a lookup on disk.
        path = None
        if run_id:
            run_id = str(UUID(run_id))
            path = next(self.runs_dir.glob(f"*_{run_id}.json"), None)
        else:
            run_id = str(uuid4())

        if path is not None:
            record = json.loads(path.read_text())
            if record["status"] == "succeeded":
                return path
            if record["status"] == "in_progress":
                # Keep the interrupted attempt when the next one is saved.
                record["attempts"][-1]["status"] = "interrupted"
        else:
            started_at = datetime.now(UTC)
            path = self.runs_dir / f"{started_at:%Y-%m-%d_%H-%M-%SZ}_{run_id}.json"
            record = {
                "schema_version": 2,
                "run_id": run_id,
                "task": task,
                "input_text": prompt,
                "skill": skill,
                "provider": self.client.provider,
                "model": self.client.model,
                "request_parameters": {"max_output_tokens": output_token_cap(self.client.model)},
                "started_at": started_at.isoformat(),
                "attempts": [],
                "duration_seconds": 0.0,
                **asdict(ModelResult()),
            }
            if experiment is not None:
                record["experiment"] = experiment
            if self.client.model != JUDGE_MODEL:
                record["ecologits_version"] = version("ecologits")
                record["electricity_mix_zone"] = DEFAULT_ELECTRICITY_MIX_ZONE

        if self.client.model != JUDGE_MODEL:
            EcoLogits.init(providers=[self.client.provider], electricity_mix_zone=DEFAULT_ELECTRICITY_MIX_ZONE)
        # Try once per pass. Rerunning the pilot picks up failed runs.
        self.call(record, path)
        return path

    def call(self, record: dict, path: Path) -> None:
        # Count the attempt before sending, even if the process is interrupted.
        attempt = {
            "started_at": datetime.now(UTC).isoformat(),
            "status": "in_progress",
            "latency_seconds": None,
            "operational_gwp_kgco2e": None,
        }
        record["attempts"].append(attempt)
        save_attempt(path, record)

        call_started = perf_counter()
        try:
            result = self.client.generate(record["input_text"], instructions=record["skill"])
        except (
            openai.APIError,
            anthropic.APIError,
            GoogleAPIError,
            httpx.RequestError,
            ConnectionError,
            TimeoutError,
            ValueError,
        ) as exc:
            status = exc.code if isinstance(exc, GoogleAPIError) else getattr(exc, "status_code", None)
            attempt["status"] = "failed"
            attempt["error"] = {"type": type(exc).__name__, "status_code": status}
            # A single task raises the error. The pilot continues with the next run.
            if "experiment" not in record:
                exc.add_note(f"Run {record['run_id']} saved to {path}")
                raise
        else:
            record.update(asdict(result))
            # Use the usage-phase GWP for operational emissions.
            gwp = ((result.impacts or {}).get("usage") or {}).get("gwp")
            attempt.update(status="succeeded", operational_gwp_kgco2e=gwp["value"] if gwp else None)
        finally:
            latency = perf_counter() - call_started
            attempt["latency_seconds"] = latency
            record["duration_seconds"] += latency
            save_attempt(path, record)


def save_attempt(path: Path, record: dict) -> None:
    # Keep the run summary in sync with the latest attempt.
    attempts = record["attempts"]
    latest = attempts[-1]
    record.update(
        status=latest["status"],
        error=latest.get("error"),
        retries=len(attempts) - 1,
        call_latency_seconds=latest["latency_seconds"],
        operational_gwp_kgco2e=latest["operational_gwp_kgco2e"],
        missing_emissions_estimate=None,
    )
    if record["model"] != JUDGE_MODEL:
        # Total emissions are unknown if any attempt has no estimate.
        record["missing_emissions_estimate"] = any(attempt["operational_gwp_kgco2e"] is None for attempt in attempts)
    save_json(path, record)


def save_json(path: Path, record: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    # Temporary File to avoid empty json results for the executions
    with NamedTemporaryFile(
        mode="w",
        encoding="utf-8",
        dir=path.parent,
        suffix=".tmp",
        delete_on_close=False,
    ) as file:
        json.dump(record, file, ensure_ascii=False, indent=2)
        file.write("\n")
        file.close()
        Path(file.name).replace(path)
