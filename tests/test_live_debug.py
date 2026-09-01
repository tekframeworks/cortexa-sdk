"""Integration smoke test for the raw Core invoke endpoint."""

import json
import os
import sys

import httpx
import pytest


@pytest.mark.skipif(
    os.getenv("CORTEXA_RUN_LIVE_TESTS") != "1",
    reason="Set CORTEXA_RUN_LIVE_TESTS=1 to run the live integration test.",
)
def test_live_invoke_debug():
    payload = {
        "query": (
            "According to the ICH Q1B photostability document in our knowledge base, "
            "why must dark controls (protected samples) be placed alongside the "
            "authentic sample during light exposure?"
        )
    }

    resp = httpx.post(
        "http://127.0.0.1:8000/api/core/invoke",
        json=payload,
        headers={"Authorization": "Bearer test-key"},
        timeout=120.0,
    )

    assert resp.status_code == 200, (
        f"Unexpected status code: {resp.status_code}\n{resp.text}"
    )

    body = resp.json()
    assert isinstance(body, dict)
    assert "response" in body
    assert (
        body.get("status") in {"completed", "ok", "success", "done"}
        or "status" not in body
    )

    sys.stdout.write(json.dumps(body, indent=2))
    sys.stdout.write("\n")
    sys.stdout.flush()
