# CURSOR_HANDOVER

> 接手本项目的 AI，必须同时阅读 MEMORY.md（获取开发铁律和 API 契约）以及 THESIS_JOURNAL.md（了解开发背景）。

## 1) 全栈技术栈（当前落地）

### 前端（`src/`）

- 框架：Vue `^3.4.0`
- 语言：TypeScript `^5.4.0`
- 构建：Vite `^5.2.0`（`@vitejs/plugin-vue ^5.0.4`）
- 路由：Vue Router `^4.6.4`
- 状态管理：Pinia `^3.0.4`
- UI 组件库：Element Plus `^2.8.4`
- 图表：ECharts `^5.5.0`
- HTTP：Axios `^1.8.4`
- Markdown 渲染：Marked `^15.0.12`

### 后端（`backend/`）

- Web 框架：Flask（`requirements.txt`，未锁版本）
- 跨域：flask-cors（未锁版本）
- 金融数据：AKShare（未锁版本）
- 数据处理：pandas / numpy（未锁版本）
- HTTP 工具：requests（未锁版本）
- 环境变量：python-dotenv（未锁版本）
- 大模型 SDK：openai（兼容 OpenAI 协议，当前代码中模型名为 `deepseek-v3.2`）
- 持久化：SQLite（`backend/database/fund_analysis.db`）

---

## 2) 核心目录结构树（只保留关键文件）

```text
workspace_test/
├─ src/
│  ├─ main.ts                               # 前端入口，注册 Element Plus / Router / Pinia
│  ├─ router/index.ts                       # 前端路由：home/market/fund/fundPk/watchlist
│  ├─ api/market.ts                         # 市场模块 API 封装（overview/trend/temperature/flows/concepts/analysis）
│  ├─ api/watchlist.ts                      # 自选模块 API 封装（GET/POST/DELETE）
│  ├─ composables/useSmartChat.ts           # SSE 流式会话通用逻辑（基金问答/追问）
│  ├─ stores/watchlistStore.ts              # 自选全局状态缓存（Pinia）
│  ├─ views/MarketOverviewPage.vue          # 市场大盘页（指数、温度计、资金流、题材、AI复盘）
│  ├─ views/FundAnalysisPage.vue            # 基金分析页（详情、走势、持仓分布、AI流式问答）
│  ├─ views/FundPkRoomPage.vue              # 基金 PK 房间页（双基金对比 + AI裁判）
│  ├─ views/Watchlist.vue                   # 自选列表页
│  └─ components/
│     ├─ FundTrendChart.vue                 # 基金净值趋势图组件（ECharts 封装）
│     ├─ IndustryDonutChart.vue             # 行业分布环图组件（ECharts 封装）
│     └─ WatchlistStar.vue                  # 基金收藏/取消收藏按钮组件
│
├─ backend/
│  ├─ app.py                                # Flask 应用装配（蓝图注册、CORS、全局异常、市场缓存预热）
│  ├─ api/__init__.py                       # 统一注册 API 蓝图
│  ├─ api/market.py                         # 市场路由层（/api/market/*）
│  ├─ api/fund.py                           # 基金路由层（详情、SSE 对话、PK 对话）
│  ├─ api/watchlist.py                      # 自选路由层（SQLite 持久化）
│  ├─ api/health.py                         # 健康检查路由
│  ├─ services/market_service.py            # 市场业务层（AKShare抓取 + 双级缓存 + LLM分析）
│  ├─ services/fund_service.py              # 基金业务层（净值/指标/持仓聚合 + 本地缓存）
│  ├─ services/llm_service.py               # 大模型封装（JSON补全、SSE流输出、诊断/比较提示词）
│  ├─ services/health_service.py            # 健康检查业务逻辑
│  ├─ utils/response.py                     # 统一响应结构封装
│  ├─ utils/exceptions.py                   # 业务异常与外部依赖异常定义
│  └─ database/
│     ├─ fund_analysis.db                   # SQLite 数据库文件
│     └─ models.py                          # 数据模型定义
│
└─ MEMORY.md                                # 项目主记忆文档（铁律/API契约/联调状态）
```

---

## 3) 核心业务流转机制（市场大盘 + 基金分析）

### A. 市场大盘模块（`/market`）

1. 前端 `MarketOverviewPage.vue` 首屏并行请求：
   - `/api/market/overview`
   - `/api/market/trend`
   - `/api/market/temperature`
   - `/api/market/sector-flows`
   - `/api/market/hot-concepts`
   - `/api/market/analysis`
2. 后端路由 `backend/api/market.py` 只做转发与统一响应包装。
3. 业务层 `backend/services/market_service.py` 执行 **双级缓存**：
   - 一级：内存缓存（默认 TTL 60 秒）
   - 二级：文件缓存（默认 TTL 300 秒）
   - 温度计 AI 总结独立 TTL：内存 900 秒 + 文件 1800 秒
4. 缓存命中优先级：
   - 内存命中 → 直接返回
   - 内存失效但文件命中 → 回填内存并返回
   - 双失效 → 实时抓取 AKShare / 生成分析 → 写入内存+文件后返回
   - 抓取失败 → 返回内置兜底数据（前端可持续渲染）
5. 应用启动时 `start_market_cache_warmup()` 会后台预热关键市场接口，降低冷启动首屏等待。

### B. 基金分析模块（`/fund` / `/analysis`）

1. 前端 `FundAnalysisPage.vue` 输入基金代码后，调用：
   - `GET /api/fund/detail/<code>` 获取基金详情（净值指标、历史序列、持仓与行业分布）
2. 后端路由 `backend/api/fund.py` 调 `fund_service.get_fund_base_info()`。
3. `fund_service.py` 数据处理链路：
   - 读取基金详情本地文件缓存（`backend/cache/fund_details/<code>.json`，TTL 12 小时）
   - 未命中则调用 AKShare 获取净值序列与持仓数据，计算收益率/夏普/回撤，组装标准返回结构
   - 成功结果写入本地文件缓存后返回
   - 基金名称映射还有独立内存缓存（30 分钟）用于减少重复拉取
4. AI 诊断与追问（SSE）：
   - 前端通过 `useSmartChat.ts` 调 `POST /api/fund/chat`（流式）
   - 后端 `llm_service.py` 结合基金上下文与历史对话，按 `text/event-stream` 逐块输出
   - 前端边收边渲染，最终形成完整诊断/追问回答

> 结论：当前“市场大盘”是标准双级缓存（内存+文件）；“基金分析详情”是以文件缓存为主并配合基金名内存缓存的组合策略，均已接入真实后端链路。

---

## 4) 必须协同阅读的文档

1. `MEMORY.md`
   - 获取开发铁律（尤其是 UTF-8 编码强约束）
   - 获取 API 契约与字段稳定性要求
   - 获取当前联调状态/缓存策略/已知风险

2. `THESIS_JOURNAL.md`
   - 获取项目背景、设计动机、阶段性演进上下文
   - 新 Agent 在改造方案前应先对齐该背景

> 若 `THESIS_JOURNAL.md` 在本地缺失，请先向项目维护者确认文档位置或补齐后再继续进行架构级改动。
