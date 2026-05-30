import asyncio
import json
import logging
import os
import re
import sys
import uuid
from pathlib import Path

from app.config import settings

logger = logging.getLogger(__name__)

WORKER_SCRIPT = Path(__file__).parent / "worker_script.py"

FALLBACK_TEMPLATES = {
    "box": "result = cq.Workplane(\"XY\").box(60, 40, 20)",
    "cylinder": "result = cq.Workplane(\"XY\").circle(30).extrude(50)",
    "sphere": "result = cq.Workplane(\"XY\").sphere(30)",
    "pipe": (
        "result = (\n"
        "    cq.Workplane(\"XY\")\n"
        "    .circle(30).circle(25)\n"
        "    .extrude(60)\n"
        ")"
    ),
    "flange": (
        "outer_r = 50\n"
        "inner_r = 20\n"
        "thickness = 10\n"
        "bolt_r = 40\n"
        "bolt_d = 5\n"
        "result = (\n"
        "    cq.Workplane(\"XY\")\n"
        "    .circle(outer_r)\n"
        "    .circle(inner_r)\n"
        "    .extrude(thickness)\n"
        "    .faces(\">Z\").workplane()\n"
        "    .circle(bolt_r).vertices(6)\n"
        "    .circle(bolt_d).cutThruAll()\n"
        ")"
    ),
    "disk": (
        "result = (\n"
        "    cq.Workplane(\"XY\")\n"
        "    .circle(25)\n"
        "    .extrude(5)\n"
        ")"
    ),
    "bracket": (
        "result = (\n"
        "    cq.Workplane(\"XY\")\n"
        "    .box(80, 80, 8)\n"
        "    .faces(\">Z\").workplane()\n"
        "    .box(8, 60, 60, combine=\"cut\")\n"
        "    .edges(\">X\").fillet(4)\n"
        ")"
    ),
}

TEMPLATE_KEYWORDS = {
    "sphere": ["sphere", "ball", "globe", "round", "marble"],
    "cylinder": ["cylinder", "rod", "shaft", "pillar", "pole", "circular"],
    "pipe": ["pipe", "tube", "hollow", "duct", "channel"],
    "flange": ["flange", "disc", "washer", "plate with holes"],
    "disk": ["circle", "disk", "coin", "round plate"],
    "bracket": ["bracket", "l-shape", "corner", "angle", "mount"],
    "box": ["box", "block", "cube", "rect", "prism", "cuboid"],
}


class WorkerPool:
    def __init__(self, size: int = None, task_timeout: int = None):
        self.size = size or getattr(settings, "cad_workers", 2)
        self.task_timeout = task_timeout or settings.cad_timeout
        self._idle: asyncio.Queue = asyncio.Queue()
        self._active: set = set()
        self._running = False
        self._start_lock = asyncio.Lock()

    async def start(self):
        async with self._start_lock:
            if self._running:
                return
            self._running = True
            for i in range(self.size):
                try:
                    await self._spawn_worker()
                    logger.info(f"CadQuery worker {i+1}/{self.size} started")
                except Exception as e:
                    logger.error(f"Failed to start worker {i+1}: {e}")

    async def stop(self):
        self._running = False
        workers = []
        while not self._idle.empty():
            w = await self._idle.get()
            workers.append(w)
        for p in self._active:
            workers.append(p)
        for w in workers:
            try:
                w.terminate()
                await asyncio.wait_for(w.wait(), timeout=5)
            except Exception:
                try:
                    w.kill()
                    await w.wait()
                except Exception:
                    pass
        logger.info("All CadQuery workers stopped")

    async def _spawn_worker(self):
        env = {**os.environ, "PYTHONUNBUFFERED": "1"}
        worker = await asyncio.create_subprocess_exec(
            sys.executable, str(WORKER_SCRIPT),
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            env=env,
        )
        line = await asyncio.wait_for(worker.stdout.readline(), timeout=15)
        if line.strip() != b"READY":
            worker.kill()
            await worker.wait()
            raise RuntimeError(f"Worker did not signal READY: {line.decode(errors='replace')}")
        await self._idle.put(worker)
        return worker

    async def execute(self, code: str, project_dir: Path) -> tuple[bool, str | None, str | None]:
        worker = await asyncio.wait_for(self._idle.get(), timeout=30)
        self._active.add(worker)

        try:
            task_id = uuid.uuid4().hex[:12]
            payload = json.dumps({"id": task_id, "code": code, "out_dir": str(project_dir)})

            worker.stdin.write(payload.encode() + b"\n")
            await worker.stdin.drain()

            line = await asyncio.wait_for(worker.stdout.readline(), timeout=self.task_timeout)
            response = json.loads(line)

            if worker.returncode is not None and worker.returncode != 0:
                self._active.discard(worker)
                self._spawn_worker()

            if response.get("status") == "ok":
                self._idle.put_nowait(worker)
                return True, response["stl"], None
            else:
                self._idle.put_nowait(worker)
                return False, None, response.get("msg", "Unknown error")
        except asyncio.TimeoutError:
            self._active.discard(worker)
            try:
                worker.kill()
                await worker.wait()
            except Exception:
                pass
            self._spawn_worker()
            return False, None, f"Execution timed out after {self.task_timeout}s"
        except Exception as e:
            self._active.discard(worker)
            try:
                worker.kill()
                await worker.wait()
            except Exception:
                pass
            self._spawn_worker()
            return False, None, str(e)

    def get_fallback_code(self, prompt: str) -> str:
        lower = prompt.lower()
        best_key = "box"
        best_score = 0
        for key, keywords in TEMPLATE_KEYWORDS.items():
            score = sum(lower.count(kw) for kw in keywords)
            if score > best_score:
                best_score = score
                best_key = key
        return FALLBACK_TEMPLATES.get(best_key, FALLBACK_TEMPLATES["box"])
