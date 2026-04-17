from __future__ import annotations

from datetime import datetime, timezone

from app.config import Settings
from app.models import RawNote
from app.schemas import HotNotesRequest
from app.services.analyzer import NoteAnalyzerService
from app.services.formatter import NoteFormatterService


def test_formatter_outputs_markdown_and_json() -> None:
    settings = Settings(enable_time_decay=False)
    analyzer = NoteAnalyzerService(settings)
    formatter = NoteFormatterService()
    request = HotNotesRequest(keyword="日本旅游", limit=2, top_n=2)
    note = RawNote(
        note_id="jp-001",
        title="日本旅游路线清单",
        author="旅记",
        url="https://example.com/jp-001",
        published_at=datetime.now(timezone.utc),
        like_count=300,
        collect_count=200,
        comment_count=40,
        share_count=20,
        tags=["日本旅游", "路线"],
        summary="适合自由行的速查路线。",
    )
    analysis_result = analyzer.analyze(request=request, notes=[note])
    payload = formatter.build_payload(
        request=request,
        adapter_name="mock",
        analysis_result=analysis_result,
    )
    markdown = formatter.to_markdown(payload)
    json_text = formatter.to_json_text(payload)

    assert "# 小红书爆款分析报告" in markdown
    assert "## Top内容" in markdown
    assert "## 标签统计" in markdown
    assert "## 分析说明" in markdown
    assert "日本旅游路线清单" in markdown
    assert '"keyword": "日本旅游"' in json_text
    assert '"adapter": "mock"' in json_text
