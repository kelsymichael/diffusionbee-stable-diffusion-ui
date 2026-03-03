import json
import pytest
from starlette.testclient import TestClient

from diffusionbee.main import app


def test_ws_generate_sends_status():
    """Without a loaded model, the endpoint should send an error."""
    client = TestClient(app)
    with client.websocket_connect("/ws/generate") as ws:
        ws.send_text(json.dumps({"prompt": "test", "steps": 5}))
        data = json.loads(ws.receive_text())
        assert data["type"] in ("error", "status")
