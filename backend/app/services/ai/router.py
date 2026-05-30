import logging

from app.config import settings
from app.services.ai.base import LLMProvider
from app.services.ai.ollama import OllamaProvider

logger = logging.getLogger(__name__)


class AIRouter:
    def __init__(self):
        self._providers: dict[str, LLMProvider] = {}
        self._load_providers()

    def _load_providers(self):
        provider = OllamaProvider()
        self._providers["ollama"] = provider

    def _get_provider(self) -> LLMProvider:
        return self._providers.get(settings.llm_provider) or self._providers["ollama"]

    async def generate_code(self, prompt: str, history: list[dict] = None, last_code: str = None) -> str | None:
        provider = self._get_provider()
        system_prompt = self._build_system_prompt()
        user_prompt = self._build_user_prompt(prompt, history or [], last_code)

        try:
            logger.info(f"Sending prompt to {provider.name()}")
            response = await provider.generate(
                prompt=user_prompt,
                system_prompt=system_prompt,
                timeout=settings.ollama_timeout,
            )
            return self._extract_code(response)
        except Exception as e:
            logger.error(f"LLM generation failed: {e}")
            return None

    async def retry_with_error(self, code: str, error: str, original_prompt: str) -> str | None:
        provider = self._get_provider()
        system_prompt = (
            "You are a CAD code generator fixing an error. "
            "The previous CadQuery code failed. Fix it and return the corrected code.\n"
            "Output ONLY the raw Python code, no explanations."
        )
        user_prompt = (
            f"Original request: {original_prompt}\n\n"
            f"Previous code:\n{code}\n\n"
            f"Error:\n{error}\n\n"
            f"Fix the code and return only the corrected Python code:"
        )

        try:
            response = await provider.generate(
                prompt=user_prompt,
                system_prompt=system_prompt,
                timeout=settings.ollama_timeout,
            )
            return self._extract_code(response)
        except Exception as e:
            logger.error(f"Retry failed: {e}")
            return None

    def _build_system_prompt(self) -> str:
        return (
            "You are a CAD code generator. You generate Python code using the CadQuery library "
            "to create 3D solid models.\n\n"
            "RULES:\n"
            "- Always use `import cadquery as cq`\n"
            "- Always assign the final result to a variable named `result` (a cq.Workplane object)\n"
            "- Do NOT call cq.exporters.export — that is handled automatically\n"
            "- Use metric units (mm)\n"
            "- Keep geometry simple and valid\n"
            "- Use parametric dimensions where possible\n"
            "- Do not include any markdown formatting or explanations\n"
            "- Output ONLY the raw Python code"
        )

    def _build_user_prompt(self, prompt: str, history: list[dict], last_code: str = None) -> str:
        context = ""
        if history:
            context = "Previous conversation:\n"
            for msg in history[-5:]:
                context += f"User: {msg['prompt']}\n"
                if msg.get("generated_code"):
                    context += f"  Used code: {msg['generated_code'][:200]}\n"
                if msg.get("error"):
                    context += f"  Error: {msg['error']}\n"

        if last_code:
            context += f"\nExisting model code to modify (keep its structure, apply the change):\n{last_code}\n"

        return f"{context}\nNew request: {prompt}\n\nGenerate CadQuery code:"

    def _extract_code(self, response: str) -> str:
        lines = response.strip().split("\n")
        clean_lines = []
        in_code = False
        for line in lines:
            if line.strip().startswith("```"):
                in_code = not in_code
                continue
            if in_code:
                clean_lines.append(line)
        if not clean_lines:
            clean_lines = [l for l in lines if not l.strip().startswith("```")]
        return "\n".join(clean_lines).strip()
