"""Smoke test: every retrieval system runs end to end on the synthetic sample.

Downloads all-MiniLM-L6-v2 (about 90 MB) on first run.
"""

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ["PATENTS_JSONL"] = str(ROOT / "data" / "sample" / "synthetic_patents.jsonl")
sys.path.insert(0, str(ROOT / "src"))

import pytest  # noqa: E402

import retrieval  # noqa: E402


@pytest.mark.parametrize("method", ["r1", "r2", "r3", "r4", "r5"])
def test_each_system_returns_on_topic_results(method):
    results = retrieval.search("battery cell coolant channel thermal runaway", method=method, top_k=5)
    assert len(results) == 5
    assert all(0 <= r["score"] <= 100 for r in results)
    # every synthetic battery patent has IPC H01M; the top hit should be one of them
    assert results[0]["ipc"].startswith("H01M")


def test_ucid_lookup_and_detail():
    assert retrieval.search("XX-0000001-A1")[0]["ucid"] == "XX-0000001-A1"
    assert retrieval.get_patent("XX-0000001-A1")["title"]


def test_flask_routes():
    import app

    client = app.app.test_client()
    assert client.get("/").status_code == 200
    page = client.get("/search?q=wireless+receiver+coil&method=r5")
    assert page.status_code == 200 and b"XX-" in page.data
    assert client.get("/patent/XX-0000002-A1").status_code == 200
