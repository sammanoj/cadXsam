from fastapi import APIRouter, HTTPException, Request

from app.schemas.project import (
    ProjectCreate,
    ProjectListItem,
    ProjectResponse,
    ProjectUpdate,
)
from app.services.storage import StorageService

router = APIRouter()


@router.get("/projects", response_model=list[ProjectListItem])
async def list_projects(request: Request):
    storage: StorageService = request.app.state.storage
    return storage.list_projects()


@router.post("/projects", response_model=ProjectResponse, status_code=201)
async def create_project(body: ProjectCreate, request: Request):
    storage: StorageService = request.app.state.storage
    project = storage.create_project(name=body.name, description=body.description)
    project["message_count"] = 0
    return project


@router.get("/projects/{project_id}", response_model=ProjectResponse)
async def get_project(project_id: str, request: Request):
    storage: StorageService = request.app.state.storage
    project = storage.get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    messages = storage.get_messages(project_id)
    project["message_count"] = len(messages)
    return project


@router.patch("/projects/{project_id}", response_model=ProjectResponse)
async def update_project(project_id: str, body: ProjectUpdate, request: Request):
    storage: StorageService = request.app.state.storage
    project = storage.update_project(
        project_id=project_id,
        name=body.name,
        description=body.description,
    )
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    messages = storage.get_messages(project_id)
    project["message_count"] = len(messages)
    return project


@router.delete("/projects/{project_id}", status_code=204)
async def delete_project(project_id: str, request: Request):
    storage: StorageService = request.app.state.storage
    if not storage.delete_project(project_id):
        raise HTTPException(status_code=404, detail="Project not found")
