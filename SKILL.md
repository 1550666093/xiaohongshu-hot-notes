---
name: xiaohongshu-hot-notes
description: Analyze Xiaohongshu hot-note opportunities from mock data and export ranked results as Markdown and JSON. Use when the user asks to analyze or rank Xiaohongshu note topics such as “抓小红书防晒爆款” or “分析露营热门内容”, and the workflow should stay within a safe adapter architecture without direct crawling.
---

# xiaohongshu-hot-notes

## Description

Analyze Xiaohongshu note opportunities for a keyword by collecting mock notes through an adapter, normalizing metrics, scoring hotness, ranking Top N notes, and writing Markdown plus JSON artifacts.

## Triggers

- 抓小红书防晒爆款
- 分析露营热门内容
- 看一下日本旅游在小红书哪些笔记最容易爆
- 输出某个关键词的小红书爆款报告

## Inputs

- `keyword`: target topic keyword, such as `防晒` or `日本旅游`
- `limit`: maximum number of notes to collect
- `top_n`: number of ranked hot notes to return
- `adapter`: `mock` by default; `mediacrawler` is a placeholder only

## Workflow

1. Run `python scripts/run_demo.py --keyword "<keyword>" --limit <limit> --top-n <top_n>`.
2. Collect notes through `app/services/collector.py`.
3. Use `MockAdapter` for runnable demo data, or keep `MediaCrawlerAdapter` as the future integration point only.
4. Normalize missing metrics to `0`.
5. Compute hot score with configurable weights and optional time decay.
6. Sort notes, extract Top N, count tags, and write JSON plus Markdown files into `output/`.

## Output Format

- JSON payload with request summary, ranked notes, tag statistics, and score configuration
- Markdown report containing:
  - `# 小红书爆款分析报告`
  - `## Top内容`
  - `## 标签统计`
  - `## 分析说明`

## Safety

- Use mock data in the current implementation.
- Do not crawl Xiaohongshu directly.
- Do not implement login, signature cracking, cookies, tokens, or anti-bot bypass.
- Treat `MediaCrawlerAdapter` as a structural placeholder only until a real MediaCrawler integration is approved and implemented.
