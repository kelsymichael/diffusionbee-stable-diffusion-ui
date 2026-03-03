import pytest
from pydantic import ValidationError

from diffusionbee.schemas import GenerateRequest


def test_generate_request_defaults():
    req = GenerateRequest(prompt="a cat")
    assert req.prompt == "a cat"
    assert req.width == 512
    assert req.height == 512
    assert req.steps == 25
    assert req.guidance_scale == 7.5
    assert req.seed is None


def test_generate_request_custom():
    req = GenerateRequest(
        prompt="a dog",
        negative_prompt="ugly",
        width=768,
        height=768,
        steps=50,
        guidance_scale=12.0,
        seed=42,
    )
    assert req.negative_prompt == "ugly"
    assert req.width == 768
    assert req.seed == 42


def test_generate_request_invalid_width():
    with pytest.raises(ValidationError):
        GenerateRequest(prompt="a cat", width=2048)


def test_generate_request_invalid_steps():
    with pytest.raises(ValidationError):
        GenerateRequest(prompt="a cat", steps=0)


def test_generate_request_empty_prompt():
    # Empty string is technically valid — prompt quality is a backend concern
    req = GenerateRequest(prompt="")
    assert req.prompt == ""
