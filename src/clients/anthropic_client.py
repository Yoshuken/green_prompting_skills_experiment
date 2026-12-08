from anthropic import Anthropic

from src.clients.result import ModelResult, serialize_impacts
from src.config import api_key
from src.constants import DEFAULT_MAX_OUTPUT_TOKENS, DEFAULT_MODELS


class AnthropicClient:
    provider = "anthropic"
    model = DEFAULT_MODELS["anthropic"]

    def generate(self, prompt: str, instructions: str) -> ModelResult:
        with Anthropic(
            api_key=api_key("ANTHROPIC_API_KEY"),
            max_retries=0,
        ) as client:
            response = client.messages.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                system=instructions,
                max_tokens=DEFAULT_MAX_OUTPUT_TOKENS,
            )

        usage = response.usage
        text = "".join(
            block.text for block in response.content if block.type == "text"
        )
        return ModelResult(
            output_text=text or None,
            response_model=response.model,
            response_id=response.id,
            finish_reason=response.stop_reason,
            input_tokens=usage.input_tokens,
            output_tokens=usage.output_tokens,
            usage=usage.model_dump(mode="json"),
            impacts=serialize_impacts(response),
        )
