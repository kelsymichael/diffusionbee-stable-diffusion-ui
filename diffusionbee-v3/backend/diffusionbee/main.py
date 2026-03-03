import asyncio
import os
from concurrent.futures import ThreadPoolExecutor
from contextlib import asynccontextmanager

import janus
from fastapi import FastAPI, WebSocket, WebSocketDisconnect

from .engine import DiffusionEngine
from .schemas import (
    CancelledEvent,
    ErrorEvent,
    GenerateRequest,
    ImageEvent,
    ProgressEvent,
    StatusEvent,
)
from .task_manager import TaskManager

DEFAULT_MODEL = "stable-diffusion-v1-5/stable-diffusion-v1-5"
OUTPUT_DIR = os.path.expanduser("~/.diffusionbee-v3/images")

engine = DiffusionEngine()
task_manager = TaskManager()
executor = ThreadPoolExecutor(max_workers=1)


@asynccontextmanager
async def lifespan(app: FastAPI):
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    yield
    task_manager.cancel_all()
    engine.unload_model()


app = FastAPI(title="DiffusionBee Backend", lifespan=lifespan)


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.get("/models/status")
async def model_status():
    return {
        "loaded": engine.is_loaded,
        "model_id": engine.model_id,
        "device": engine.device,
    }


@app.websocket("/ws/generate")
async def ws_generate(websocket: WebSocket):
    await websocket.accept()
    job = task_manager.create_job()
    queue: janus.Queue[str] = janus.Queue()

    try:
        raw = await websocket.receive_text()
        request = GenerateRequest.model_validate_json(raw)

        # Load model if needed
        if not engine.is_loaded:
            await websocket.send_text(
                StatusEvent(message="Loading model...").model_dump_json()
            )
            loop = asyncio.get_running_loop()
            await loop.run_in_executor(executor, engine.load_model, DEFAULT_MODEL)
            await websocket.send_text(
                StatusEvent(message="Model loaded").model_dump_json()
            )

        # Progress callback (called from worker thread)
        def on_progress(step: int, total: int):
            msg = ProgressEvent(step=step, total=total).model_dump_json()
            queue.sync_q.put_nowait(msg)

        # Launch inference in thread pool
        loop = asyncio.get_running_loop()
        future = loop.run_in_executor(
            executor,
            lambda: engine.generate(
                prompt=request.prompt,
                negative_prompt=request.negative_prompt,
                output_dir=OUTPUT_DIR,
                width=request.width,
                height=request.height,
                steps=request.steps,
                guidance_scale=request.guidance_scale,
                seed=request.seed,
                stop_event=job.stop_event,
                progress_cb=on_progress,
            ),
        )

        await websocket.send_text(
            StatusEvent(message="Generating...").model_dump_json()
        )

        # Stream progress while inference runs
        while not future.done():
            try:
                msg = await asyncio.wait_for(queue.async_q.get(), timeout=0.1)
                await websocket.send_text(msg)
            except asyncio.TimeoutError:
                pass

        # Drain remaining messages
        while not queue.async_q.empty():
            msg = await queue.async_q.get()
            await websocket.send_text(msg)

        # Send result
        try:
            image_path = await asyncio.wrap_future(future)
            await websocket.send_text(
                ImageEvent(image_path=image_path).model_dump_json()
            )
        except InterruptedError:
            await websocket.send_text(CancelledEvent().model_dump_json())
        except Exception as exc:
            await websocket.send_text(
                ErrorEvent(message=str(exc)).model_dump_json()
            )

    except WebSocketDisconnect:
        task_manager.cancel_job(job.id)
    except Exception as exc:
        try:
            await websocket.send_text(
                ErrorEvent(message=str(exc)).model_dump_json()
            )
        except Exception:
            pass
    finally:
        queue.close()
        await queue.wait_closed()
        task_manager.remove_job(job.id)


@app.post("/cancel/{job_id}")
async def cancel_job(job_id: str):
    cancelled = task_manager.cancel_job(job_id)
    return {"cancelled": cancelled}
