from dataclasses import dataclass

from ecologits import EcoLogits
from google import genai

from src.clients.result import ModelResult, serialize_impacts
from src.config import api_key
from src.constants import DEFAULT_MODELS, JUDGE_MODEL, output_token_cap


@dataclass
class GeminiClient:
    provider = "google_genai"
    model: str = DEFAULT_MODELS["google_genai"]

    def generate(self, prompt: str, instructions: str) -> ModelResult:
        with genai.Client(api_key=api_key("GEMINI_API_KEY")) as client:
            generate = client.models.generate_content
            if self.model == JUDGE_MODEL and self.provider in EcoLogits.config.providers:
                # EcoLogits wraps Gemini globally. Use the original SDK method for this judge call.
                generate = generate.__wrapped__
            response = generate(
                model=self.model,
                contents=prompt,
                config=genai.types.GenerateContentConfig(
                    max_output_tokens=output_token_cap(self.model),
                    system_instruction=instructions,
                ),
            )

        usage = response.usage_metadata
        output_tokens = None
        if usage and usage.candidates_token_count is not None:
            output_tokens = usage.candidates_token_count + (usage.thoughts_token_count or 0)
        finish_reason = response.candidates[0].finish_reason if response.candidates else None
        return ModelResult(
            output_text=response.text,
            response_model=response.model_version,
            response_id=response.response_id,
            finish_reason=finish_reason.value if finish_reason else None,
            input_tokens=usage.prompt_token_count if usage else None,
            output_tokens=output_tokens,
            usage=usage.model_dump(mode="json") if usage else None,
            impacts=serialize_impacts(response),
        )
