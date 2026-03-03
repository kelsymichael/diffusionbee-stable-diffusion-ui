import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect

from .schemas import GenerateRequest, ProgressEvent, ImageEvent, ErrorEvent, StatusEvent
from .task_manager import TaskManager

task_manager = TaskManager()


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    task_manager.cancel_all()


app = FastAPI(title="DiffusionBee Backend", lifespan=lifespan)


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.websocket("/ws/generate")
async def ws_generate(websocket: WebSocket):
    await websocket.accept()
    job = task_manager.create_job()

    try:
        raw = await websocket.receive_text()
        request = GenerateRequest.model_validate_json(raw)

        await websocket.send_text(
            StatusEvent(message="Generation not yet implemented").model_dump_json()
        )
    except WebSocketDisconnect:
        task_manager.cancel_job(job.id)
    finally:
        task_manager.remove_job(job.id)
