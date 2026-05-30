from abc import ABC, abstractmethod


class LLMProvider(ABC):
    @abstractmethod
    async def generate(self, prompt: str, system_prompt: str = None, timeout: int = 60) -> str:
        ...

    @abstractmethod
    def name(self) -> str:
        ...
