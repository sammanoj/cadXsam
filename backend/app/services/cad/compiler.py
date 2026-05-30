import os

from app.services.ai.router import AIRouter


class CadCompiler:
    def __init__(self):
        self.ai = AIRouter()

    async def compile_prompt(self, prompt: str, history: list[dict] = None) -> str | None:
        return await self.ai.generate_code(prompt, history or [])
