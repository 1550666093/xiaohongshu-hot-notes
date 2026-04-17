from __future__ import annotations

from datetime import datetime
from pathlib import Path

from app.config import Settings, load_settings
from app.schemas import HotNotesRequest, HotNotesResponse
from app.services.analyzer import NoteAnalyzerService
from app.services.collector import NoteCollectorService
from app.services.formatter import NoteFormatterService
from app.utils.logging import get_logger


class HotNotesOrchestrator:
    def __init__(
        self,
        settings: Settings | None = None,
        collector: NoteCollectorService | None = None,
        analyzer: NoteAnalyzerService | None = None,
        formatter: NoteFormatterService | None = None,
    ) -> None:
        self.settings = settings or load_settings()
        self.collector = collector or NoteCollectorService(self.settings)
        self.analyzer = analyzer or NoteAnalyzerService(self.settings)
        self.formatter = formatter or NoteFormatterService()
        self.logger = get_logger(__name__)

    def run(self, request: HotNotesRequest) -> HotNotesResponse:
        adapter_name, notes = self.collector.collect(
            keyword=request.keyword,
            limit=request.limit,
            adapter_name=request.adapter,
        )
        analysis_result = self.analyzer.analyze(request=request, notes=notes)
        payload = self.formatter.build_payload(
            request=request,
            adapter_name=adapter_name,
            analysis_result=analysis_result,
        )
        json_text = self.formatter.to_json_text(payload)
        markdown_text = self.formatter.to_markdown(payload)
        json_path, markdown_path = self._write_outputs(
            keyword=request.keyword,
            json_text=json_text,
            markdown_text=markdown_text,
        )
        self.logger.info("Wrote outputs json=%s markdown=%s", json_path, markdown_path)
        return HotNotesResponse(
            keyword=request.keyword,
            adapter=adapter_name,
            collected_count=len(notes),
            top_n=len(payload["top_notes"]),
            json_path=str(json_path),
            markdown_path=str(markdown_path),
            json_payload=payload,
            markdown_report=markdown_text,
        )

    def _write_outputs(self, keyword: str, json_text: str, markdown_text: str) -> tuple[Path, Path]:
        output_dir = self.settings.output_dir
        output_dir.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        slug = self._slugify(keyword)
        base_name = f"xiaohongshu_hot_notes_{slug}_{timestamp}"
        json_path = output_dir / f"{base_name}.json"
        markdown_path = output_dir / f"{base_name}.md"
        json_path.write_text(json_text, encoding="utf-8")
        markdown_path.write_text(markdown_text, encoding="utf-8")
        return json_path, markdown_path

    def _slugify(self, value: str) -> str:
        cleaned = "".join(char.lower() if char.isalnum() else "_" for char in value)
        collapsed = "_".join(part for part in cleaned.split("_") if part)
        return collapsed or "keyword"
