import threading
import pytest

from diffusionbee.engine import DiffusionEngine, get_device


def test_get_device_returns_string():
    device = get_device()
    assert device in ("mps", "cuda", "cpu")


def test_engine_init():
    engine = DiffusionEngine()
    assert engine.model_id is None
    assert not engine.is_loaded


class TestEngineGenerate:
    """Integration test — only runs if a model is available.

    Mark with @pytest.mark.slow and skip in CI.
    """

    @pytest.mark.slow
    def test_generate_produces_image(self, tmp_path):
        engine = DiffusionEngine()
        engine.load_model("stable-diffusion-v1-5/stable-diffusion-v1-5")

        progress_steps = []

        def on_progress(step, total):
            progress_steps.append((step, total))

        stop = threading.Event()
        output_dir = str(tmp_path)

        path = engine.generate(
            prompt="a red square on white background",
            output_dir=output_dir,
            steps=5,
            stop_event=stop,
            progress_cb=on_progress,
        )

        assert path.endswith(".png")
        assert len(progress_steps) > 0

    @pytest.mark.slow
    def test_generate_cancellation(self, tmp_path):
        engine = DiffusionEngine()
        engine.load_model("stable-diffusion-v1-5/stable-diffusion-v1-5")

        stop = threading.Event()
        stop.set()  # Pre-cancel

        with pytest.raises(InterruptedError):
            engine.generate(
                prompt="test",
                output_dir=str(tmp_path),
                steps=20,
                stop_event=stop,
                progress_cb=lambda s, t: None,
            )
