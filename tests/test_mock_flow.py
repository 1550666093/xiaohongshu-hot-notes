from __future__ import annotations

import json
from pathlib import Path

from app.config import Settings
from app.schemas import HotNotesRequest
from app.services.orchestrator import HotNotesOrchestrator


def test_mock_flow_writes_output_files(tmp_path) -> None:
    output_dir = tmp_path / "output"
    settings = Settings(output_dir=output_dir)
    orchestrator = HotNotesOrchestrator(settings=settings)
    request = HotNotesRequest(keyword="防晒", limit=15, top_n=5, adapter="mock")

    response = orchestrator.run(request)

    json_path = Path(response.json_path)
    markdown_path = Path(response.markdown_path)
    assert response.adapter == "mock"
    assert response.collected_count == 15
    assert response.top_n == 5
    assert json_path.exists()
    assert markdown_path.exists()

    payload = json.loads(json_path.read_text(encoding="utf-8"))
    markdown = markdown_path.read_text(encoding="utf-8")
    assert payload["keyword"] == "防晒"
    assert len(payload["top_notes"]) == 5
    assert markdown.startswith("# 小红书爆款分析报告")
