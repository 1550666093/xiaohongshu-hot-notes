from __future__ import annotations

import json
from dataclasses import asdict

from app.exceptions import FormattingError
from app.models import AnalysisResult
from app.schemas import HotNotesRequest
from app.utils.logging import get_logger


class NoteFormatterService:
    def __init__(self) -> None:
        self.logger = get_logger(__name__)

    def build_payload(
        self,
        request: HotNotesRequest,
        adapter_name: str,
        analysis_result: AnalysisResult,
    ) -> dict:
        summary_dict = asdict(analysis_result.summary)
        payload = {
            "keyword": request.keyword,
            "adapter": adapter_name,
            "limit": request.limit,
            "top_n": analysis_result.summary.top_n,
            "summary": summary_dict,
            "top_notes": [self._serialize_note(note) for note in analysis_result.top_notes],
            "tag_stats": [asdict(item) for item in analysis_result.tag_stats],
        }
        self.logger.info("Built JSON payload with %s top notes", len(payload["top_notes"]))
        return payload

    def to_json_text(self, payload: dict) -> str:
        try:
            return json.dumps(payload, ensure_ascii=False, indent=2)
        except TypeError as exc:
            raise FormattingError(f"Failed to encode payload as JSON: {exc}") from exc

    def to_markdown(self, payload: dict) -> str:
        try:
            weights = payload["summary"]["score_weights"]
            formula = (
                f"like_count * {weights['like_count']} + "
                f"collect_count * {weights['collect_count']} + "
                f"comment_count * {weights['comment_count']} + "
                f"share_count * {weights['share_count']}"
            )
            lines = [
                "# 小红书爆款分析报告",
                "",
                f"- 关键词：{payload['keyword']}",
                f"- 数据来源：{payload['adapter']}",
                f"- 拉取数量：{payload['summary']['collected_count']}",
                f"- 输出 Top N：{payload['summary']['top_n']}",
                "",
                "## Top内容",
                "",
            ]
            for index, note in enumerate(payload["top_notes"], start=1):
                lines.extend(
                    [
                        f"### {index}. {note['title']}",
                        f"- 作者：{note['author']}",
                        f"- 热度分数：{note['hot_score']}",
                        (
                            f"- 互动数据：点赞 {note['like_count']} / 收藏 {note['collect_count']} "
                            f"/ 评论 {note['comment_count']} / 分享 {note['share_count']}"
                        ),
                        f"- 标签：{', '.join(note['tags']) if note['tags'] else '无'}",
                        f"- 发布时间：{note['published_at'] or '未知'}",
                        f"- 链接：{note['url']}",
                        f"- 摘要：{note['summary'] or '无'}",
                        "",
                    ]
                )

            lines.extend(["## 标签统计", ""])
            if payload["tag_stats"]:
                for item in payload["tag_stats"]:
                    lines.append(f"- {item['tag']}: {item['count']}")
            else:
                lines.append("- 无标签数据")
            lines.extend(
                [
                    "",
                    "## 分析说明",
                    "",
                    f"- 热度分数公式：{formula}。",
                    f"- 当前权重配置：{payload['summary']['score_weights']}",
                    (
                        f"- 时间衰减：{'开启' if payload['summary']['time_decay_enabled'] else '关闭'}"
                        f"，半衰期 {payload['summary']['time_decay_half_life_hours']} 小时。"
                    ),
                    "- 缺失互动字段按 0 处理。",
                ]
            )
            return "\n".join(lines).strip() + "\n"
        except KeyError as exc:
            raise FormattingError(f"Markdown payload is missing required field: {exc}") from exc

    def _serialize_note(self, note) -> dict:
        note_dict = asdict(note)
        if note.published_at is not None:
            note_dict["published_at"] = note.published_at.isoformat()
        else:
            note_dict["published_at"] = None
        return note_dict
