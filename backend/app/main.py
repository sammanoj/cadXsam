from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.routers import export, projects, prompt
from app.services.cad.executor import WorkerPool
from app.services.storage import StorageService


@asynccontextmanager
async def lifespan(app: FastAPI):
    storage = StorageService()
    storage.ensure_dirs()
    app.state.storage = storage

    pool = WorkerPool()
    await pool.start()
    app.state.cad_pool = pool

    yield

    await pool.stop()


app = FastAPI(title=settings.project_name, version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(prompt.router, prefix="/api", tags=["prompt"])
app.include_router(projects.router, prefix="/api", tags=["projects"])
app.include_router(export.router, prefix="/api", tags=["export"])

app.mount("/output", StaticFiles(directory=settings.projects_dir), name="output")


@app.get("/api/health")
async def health():
    return {"status": "ok", "project": settings.project_name}
