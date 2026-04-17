# xiaohongshu-hot-notes

一个基于 Adapter 架构的小红书爆款笔记分析 skill。当前版本严格使用 mock 数据跑通整条链路，完成关键词输入、数据标准化、热度评分、Top N 排序、Markdown 报告输出和 JSON 输出，并为后续接入 MediaCrawler 预留唯一允许的真实采集入口。

## 项目说明

- 输入：`keyword`、`limit`、`top_n`
- 数据来源：当前仅 `MockAdapter`
- 输出：
  - `output/` 下的 Markdown 报告
  - `output/` 下的 JSON 结果
- 热度评分公式：

```text
hot_score =
  like_count * 1.0 +
  collect_count * 1.5 +
  comment_count * 1.2 +
  share_count * 1.0
```

说明：

- 缺失字段按 `0` 处理
- 权重支持通过环境变量配置
- 支持可选时间衰减

## 项目结构

```text
.
├── SKILL.md
├── README.md
├── requirements.txt
├── .env.example
├── app
│   ├── main.py
│   ├── config.py
│   ├── models.py
│   ├── schemas.py
│   ├── exceptions.py
│   ├── services
│   │   ├── collector.py
│   │   ├── analyzer.py
│   │   ├── formatter.py
│   │   ├── orchestrator.py
│   │   └── adapters
│   │       ├── base.py
│   │       ├── mock_adapter.py
│   │       └── mediacrawler_adapter.py
│   └── utils
│       ├── logging.py
│       ├── retry.py
│       └── rate_limit.py
├── scripts
│   └── run_demo.py
├── tests
│   ├── test_analyzer.py
│   ├── test_formatter.py
│   └── test_mock_flow.py
└── output
```

## 如何运行

1. 安装依赖：

```bash
python -m pip install -r requirements.txt
```

2. 可选：参考 `.env.example` 配置环境变量。

3. 运行 demo：

```bash
python scripts/run_demo.py --keyword "防晒"
```

也可以指定数量：

```bash
python scripts/run_demo.py --keyword "日本旅游" --limit 18 --top-n 6
```

运行后会：

- 在终端打印关键词、适配器、输出文件路径和 Top 榜单
- 在 `output/` 目录生成 `.json` 和 `.md`

## 如何测试

```bash
pytest
```

测试覆盖点：

- score 计算
- 排序逻辑
- 缺失字段处理
- Markdown 输出
- mock 全流程输出文件

## 如何接入 MediaCrawler

当前仓库**不包含任何真实爬取逻辑**。如需接入真实数据，唯一推荐方式是通过 `app/services/adapters/mediacrawler_adapter.py` 对接 MediaCrawler。

建议流程：

1. 在独立环境中准备好 MediaCrawler 项目。
2. 在 `Settings` 中补充 MediaCrawler 运行所需配置，例如项目路径或入口命令。
3. 在 `MediaCrawlerAdapter.search_notes()` 中完成：
   - 调用 MediaCrawler
   - 读取其输出
   - 映射到 `RawNote`
4. 保持其他服务层不变。

必须遵守：

- 不要在本仓库内直接实现小红书接口抓取
- 不要写签名逆向、登录态处理、cookie/token 管理
- 不要伪造“真实抓取成功”

## 风险说明

- 当前分析结果完全基于 mock 数据，只用于演示流程和验证 skill 可调用性。
- 小红书真实平台规则、数据结构和合规要求可能变化，真实采集必须由外部 MediaCrawler 方案负责。
- 若后续接入真实数据，需额外验证字段映射、频率控制、异常处理和合规边界。
