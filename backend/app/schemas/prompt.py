from pydantic import BaseModel


class PromptRequest(BaseModel):
    prompt: str
    project_id: str | None = None
    regenerate: bool = False


class PromptResponse(BaseModel):
    project_id: str
    message_id: str
    prompt: str
    generated_code: str
    stl_url: str | None = None
    error: str | None = None


class CodeGenerationRequest(BaseModel):
    prompt: str
    history: list[dict] = []


class CodeExecuteRequest(BaseModel):
    code: str
    project_id: str
