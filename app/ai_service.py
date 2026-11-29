from openai import AsyncOpenAI


class AIService:
    def __init__(self, api_key: str, model: str) -> None:
        self.client = AsyncOpenAI(
            api_key=api_key,
            timeout=20.0,
            max_retries=1,
        )
        self.model = model

    async def generate_answer(self, question: str) -> str:
        response = await self.client.responses.create(
            model=self.model,
            instructions=(
                "You are a helpful assistant. Answer clearly. "
                "If you are uncertain, say so rather than inventing facts."
            ),
            input=question,
            max_output_tokens=500,
        )

        answer = response.output_text
        if not answer or not answer.strip():
            raise RuntimeError("The model returned an empty response")

        return answer.strip()

    async def close(self) -> None:
        await self.client.close()
