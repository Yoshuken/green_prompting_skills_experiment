from openai import OpenAI

from src.clients.result import ModelResult, serialize_impacts
from src.config import api_key
from src.constants import DEFAULT_MAX_OUTPUT_TOKENS, DEFAULT_MODELS


class OpenAIClient:
    provider = "openai"
    model = DEFAULT_MODELS["openai"]

    def generate(self, prompt: str, instructions: str) -> ModelResult:
        with OpenAI(
            api_key=api_key("OPENAI_API_KEY"),
            max_retries=0,
        ) as client:
            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "developer", "content": instructions},
                    {"role": "user", "content": prompt},
                ],
                max_completion_tokens=DEFAULT_MAX_OUTPUT_TOKENS,
                store=False,
            )

        usage = response.usage
        choice = response.choices[0] if response.choices else None
        return ModelResult(
            output_text=choice.message.content if choice else None,
            response_model=response.model,
            response_id=response.id,
            finish_reason=choice.finish_reason if choice else None,
            input_tokens=usage.prompt_tokens if usage else None,
            output_tokens=usage.completion_tokens if usage else None,
            usage=usage.model_dump(mode="json") if usage else None,
            impacts=serialize_impacts(response),
        )
