import json
import logging

from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.requests import Request

from app.schemas.prompt import PromptRequest, PromptResponse
from app.services.ai.router import AIRouter
from app.services.cad.executor import WorkerPool
from app.services.storage import StorageService

logger = logging.getLogger(__name__)

router = APIRouter()


async def _process_prompt(
    prompt_text: str,
    project_id: str | None,
    storage: StorageService,
    pool: WorkerPool,
) -> PromptResponse:
    project = storage.get_project(project_id) if project_id else None
    if project_id and not project:
        raise HTTPException(status_code=404, detail="Project not found")
    if not project:
        project = storage.get_or_create_default_project()

    pid = project["id"]
    messages = storage.get_messages(pid)
    last_code = messages[-1]["generated_code"] if messages else None

    ai_router = AIRouter()
    project_dir = storage.get_project_dir(pid)

    code = await ai_router.generate_code(
        prompt=prompt_text,
        history=messages,
        last_code=last_code,
    )
    was_llm = bool(code)

    if not code:
        code = pool.get_fallback_code(prompt_text)

    error = None
    stl_path = None
    if code:
        success, stl_rel, err = await pool.execute(code, project_dir)

        if not success and was_llm and err:
            logger.info(f"LLM code failed, retrying with error: {err[:100]}")
            retry_code = await ai_router.retry_with_error(code, err, prompt_text)
            if retry_code:
                retry_success, retry_stl, retry_err = await pool.execute(retry_code, project_dir)
                if retry_success:
                    code = retry_code
                    stl_path = f"/output/{pid}/{retry_stl}"
                else:
                    error = retry_err
            else:
                error = err
        elif success:
            stl_path = f"/output/{pid}/{stl_rel}"
        else:
            error = err
    else:
        error = "Failed to generate any code"

    message = storage.save_message(
        project_id=pid,
        prompt_text=prompt_text,
        generated_code=code,
        stl_path=stl_path,
        error=error,
    )

    return PromptResponse(
        project_id=pid,
        message_id=message["id"],
        prompt=prompt_text,
        generated_code=code or "",
        stl_url=stl_path,
        error=error,
    )


@router.post("/prompt", response_model=PromptResponse)
async def handle_prompt(req: PromptRequest, request: Request):
    storage: StorageService = request.app.state.storage
    pool: WorkerPool = request.app.state.cad_pool
    return await _process_prompt(req.prompt, req.project_id, storage, pool)


@router.websocket("/ws/{project_id}")
async def websocket_endpoint(websocket: WebSocket, project_id: str):
    await websocket.accept()
    storage = StorageService()
    storage.ensure_dirs()
    pool = WorkerPool()
    await pool.start()

    try:
        while True:
            data = await websocket.receive_text()
            payload = json.loads(data)
            prompt_text = payload.get("prompt", "")
            response = await _process_prompt(prompt_text, project_id, storage, pool)
            await websocket.send_json(response.model_dump())
    except WebSocketDisconnect:
        pass
    finally:
        await pool.stop()
