"""Live Geniffy round-trip test; skipped when SDK or API key is unavailable."""
import os
import pytest

if not os.environ.get("GENIFFY_API_KEY"):
    pytest.skip("GENIFFY_API_KEY not configured", allow_module_level=True)

pytest.importorskip("geniffy")
import memory


def test_roundtrip():
    src = memory.remember("test", "rina", "2026-12-15: Rina ordered 20 kg atta and paid Rs 450, Rs 450 due. ORDER_JSON=[{\"name\":\"atta\",\"qty\":20,\"unit\":\"kg\"}]")
    assert src is not None
    assert "atta" in memory.recall("test", "rina", "same as last time").lower()
    memory.forget("test", "rina")
