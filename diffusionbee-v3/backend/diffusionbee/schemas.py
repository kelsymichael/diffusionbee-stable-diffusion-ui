from pydantic import BaseModel, Field


class GenerateRequest(BaseModel):
    prompt: str
    negative_prompt: str = ""
    width: int = Field(default=512, ge=256, le=1024)
    height: int = Field(default=512, ge=256, le=1024)
    steps: int = Field(default=25, ge=1, le=100)
    guidance_scale: float = Field(default=7.5, ge=1.0, le=30.0)
    seed: int | None = None


class ProgressEvent(BaseModel):
    type: str = "progress"
    step: int
    total: int


class ImageEvent(BaseModel):
    type: str = "done"
    image_path: str


class ErrorEvent(BaseModel):
    type: str = "error"
    message: str


class CancelledEvent(BaseModel):
    type: str = "cancelled"


class StatusEvent(BaseModel):
    type: str = "status"
    message: str
