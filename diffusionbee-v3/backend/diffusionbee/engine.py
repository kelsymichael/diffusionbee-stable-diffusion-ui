import os
import platform
import threading
import time
import uuid
from pathlib import Path

import torch
from PIL import Image


def get_device() -> str:
    if platform.system() == "Darwin" and platform.machine() == "arm64":
        if torch.backends.mps.is_available():
            return "mps"
    if torch.cuda.is_available():
        return "cuda"
    return "cpu"


class DiffusionEngine:
    def __init__(self) -> None:
        self.model_id: str | None = None
        self.pipe = None
        self.device = get_device()

    @property
    def is_loaded(self) -> bool:
        return self.pipe is not None

    def load_model(self, model_id: str) -> None:
        if self.model_id == model_id and self.pipe is not None:
            return

        from diffusers import StableDiffusionPipeline

        dtype = torch.float32 if self.device == "mps" else torch.float16
        self.pipe = StableDiffusionPipeline.from_pretrained(
            model_id,
            torch_dtype=dtype,
            use_safetensors=True,
        ).to(self.device)

        if self.device == "mps":
            self.pipe.enable_attention_slicing()

        self.model_id = model_id

    def unload_model(self) -> None:
        self.pipe = None
        self.model_id = None
        if torch.cuda.is_available():
            torch.cuda.empty_cache()

    def generate(
        self,
        prompt: str,
        output_dir: str,
        negative_prompt: str = "",
        width: int = 512,
        height: int = 512,
        steps: int = 25,
        guidance_scale: float = 7.5,
        seed: int | None = None,
        stop_event: threading.Event | None = None,
        progress_cb=None,
    ) -> str:
        if self.pipe is None:
            raise RuntimeError("No model loaded. Call load_model() first.")

        if stop_event and stop_event.is_set():
            raise InterruptedError("Cancelled before start")

        generator = None
        if seed is not None:
            generator = torch.Generator(device="cpu").manual_seed(seed)

        def step_callback(pipe, step_index, timestep, callback_kwargs):
            if stop_event and stop_event.is_set():
                raise InterruptedError("Cancelled by user")
            if progress_cb:
                progress_cb(step_index + 1, steps)
            return callback_kwargs

        result = self.pipe(
            prompt=prompt,
            negative_prompt=negative_prompt if negative_prompt else None,
            width=width,
            height=height,
            num_inference_steps=steps,
            guidance_scale=guidance_scale,
            generator=generator,
            callback_on_step_end=step_callback,
        )

        image: Image.Image = result.images[0]
        filename = f"{int(time.time())}_{uuid.uuid4().hex[:8]}.png"
        out_path = str(Path(output_dir) / filename)
        image.save(out_path)

        return out_path
