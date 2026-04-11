## 项目概述（一句话）

基于 Vue3 + Element Plus + ECharts 构建的智能基金分析系统，现已升级为前后端分离的全栈单体仓库（Monorepo）：前端负责可视化交互，后端基于 Flask 承接 API、AKShare 金融数据与大模型服务接入。

## 技术栈与核心依赖

- **前端框架与语言**
  - Vue 3（Composition API，`<script setup>`）
  - TypeScript
  - Vite
- **前端 UI 与可视化**
  - Element Plus
  - ECharts
- **后端框架与数据能力**
  - Flask
  - Flask-CORS
  - AKShare
  - pandas
  - numpy
  - requests
  - python-dotenv
  - SQLite（内置 `sqlite3`）
- **工程规则**
  - `.cursor/rules/frontend-rules.mdc`（前端）
  - `.cursor/rules/backend-rules.mdc`（后端）

## 核心目录结构

- `src/`：前端源码（视图、路由、状态、API 抽象等）
- `backend/`
  - `app.py`：Flask 主入口（应用工厂、CORS、蓝图注册、全局异常处理）
  - `requirements.txt`：后端依赖清单
  - `api/`：路由层（Controller）
    - `__init__.py`：统一注册蓝图
    - `health.py`：健康检查接口 `GET /api/health`
    - `market.py`：市场看板接口 `GET /api/market/overview`
  - `services/`：业务逻辑层
    - `health_service.py`：健康检查业务
    - `fund_service.py`：外部服务调用兜底模板（AKShare/LLM）
    - `market_service.py`：市场指数实时行情聚合与格式化
  - `utils/`：通用工具层
    - `response.py`：统一 JSON 响应封装
    - `exceptions.py`：业务异常与外部服务异常类型
  - `database/`：数据层（SQLite）
    - `init_db.py`：数据库初始化脚本
    - `models.py`：轻量数据模型定义

## 核心 API 契约

### 1. 健康检查

- **Method**：`GET`
- **Path**：`/api/health`
- **用途**：检查后端服务是否正常启动
- **成功响应示例**：

```json
{
  "code": 200,
  "msg": "服务健康状态正常",
  "data": {
    "status": "ok"
  }
}
```

### 2. 基金基础信息

- **Method**：`GET`
- **Path**：`/api/fund/info/<code>`
- **用途**：根据基金代码返回基金基础概况，供基金分析页顶部卡片使用
- **当前已跑通字段**：`code`、`name`、`nav`、`dailyGrowthRate`、`oneYearReturn`、`sharpeRatio`、`maxDrawdown`
- **成功响应示例**：

```json
{
  "code": 200,
  "msg": "获取基金信息成功",
  "data": {
    "code": "011598",
    "name": "易方达蓝筹精选混合",
    "nav": 1.2089,
    "dailyGrowthRate": 0.0012,
    "oneYearReturn": 0.1532,
    "sharpeRatio": 1.2345,
    "maxDrawdown": -0.1825,
    "history": {
      "dates": ["2026-02-06", "2026-02-07", "2026-02-08"],
      "values": [1.1821, 1.1864, 1.1902]
    }
  }
}
```

- **当前限制**：当历史净值序列抓取或标准化失败时，基础概况字段仍正常返回，但 `history` 可能为 `null`。

### 3. 市场看板概览（大盘指数）

- **Method**：`GET`
- **Path**：`/api/market/overview`
- **用途**：返回市场看板页所需的国内主要宽基指数实时行情。
- **覆盖指数**：上证指数、深证成指、创业板指、沪深300。
- **字段说明**：
  - `name`：指数名称
  - `latest`：最新点位
  - `change`：涨跌额
  - `changeRate`：涨跌幅（%）
- **成功响应示例**：

```json
{
  "code": 200,
  "msg": "获取成功",
  "data": [
    {
      "name": "上证指数",
      "latest": 3088.34,
      "change": 15.2,
      "changeRate": 0.49
    },
    {
      "name": "深证成指",
      "latest": 9472.11,
      "change": -21.35,
      "changeRate": -0.22
    },
    {
      "name": "创业板指",
      "latest": 1865.73,
      "change": 8.14,
      "changeRate": 0.44
    },
    {
      "name": "沪深300",
      "latest": 3571.28,
      "change": -5.76,
      "changeRate": -0.16
    }
  ]
}
```

- **异常行为**：默认使用新浪财经实时数据；若发生网络异常、字段异常或解析失败，将自动降级为硬编码演示大盘数据，接口仍返回 `code=200` 与稳定结构。

### 4. 市场温度计（全市场涨跌家数）

- **Method**：`GET`
- **Path**：`/api/market/temperature`
- **用途**：返回 A 股全市场上涨/下跌/平盘家数与涨跌比。
- **数据源**：AKShare `stock_zh_a_spot_em`。
- **返回字段**：
  - `advanceCount`：上涨家数
  - `declineCount`：下跌家数
  - `flatCount`：平盘家数
  - `advanceDeclineRatio`：涨跌比
- **缓存策略**：60 秒内存缓存，命中缓存直接返回。

### 5. 行业资金流向

- **Method**：`GET`
- **Path**：`/api/market/sector-flows`
- **用途**：返回当日行业主力资金净流入前 3 与净流出前 2。
- **数据源**：AKShare `stock_sector_fund_flow_rank`（行业资金流，今日）。
- **返回字段**：
  - `name`：行业名称
  - `netInflow`：净流入额（负数表示净流出）
  - `direction`：`in/out`
  - `intensity`：`strong/medium/weak`
- **缓存策略**：60 秒内存缓存，命中缓存直接返回。

### 6. 自选基金（SQLite 持久化，单用户模式）

- **Method**：`GET`
- **Path**：`/api/watchlist`
- **用途**：获取自选基金列表。

- **Method**：`POST`
- **Path**：`/api/watchlist`
- **用途**：添加自选基金，请求体字段：`fundCode`、`fundName`。

- **Method**：`DELETE`
- **Path**：`/api/watchlist/<code>`
- **用途**：按基金代码移除自选。

- **模式说明**：当前后端未接入登录，统一使用默认 `user_id = "demo_user"` 执行增删查。
- **返回结构**：统一返回 `{"code": 200/400/500, "msg": "...", "data": {"userId": "demo_user", "items": [...]}}`。

### 7. 基金详情（含重仓股与行业分布）

- **Method**：`GET`
- **Path**：`/api/fund/detail/<code>`
- **用途**：返回基金分析页所需的基础概况 + 历史净值 + 持仓分布数据。
- **新增字段**：`fundHolding`
  - `positions`：重仓股 Top10（`stockName`、`stockCode`、`positionRatio`）
  - `industryDistribution`：行业分布（`name`、`value`）
  - `message`：抓取失败或无披露数据时返回 `"暂无持仓公开数据"`

### 8. 基金 AI 多轮对话

- **Method**：`POST`
- **Path**：`/api/fund/chat`
- **用途**：基于基金上下文（概况、持仓、行业分布）执行多轮追问。
- **请求字段**：`fundCode`、`history`、`message`
- **返回字段**：`answer`


## 当前开发状态

- **已完成**
  - 前端主页面体系：首页、市场看板、基金分析、基金 PK、自选基金。
  - 前端基础交互与 Mock 数据链路（含图表、联动、收藏等）。
  - 项目规则拆分完成：前端规则与后端规则独立维护。
  - 后端规则已强化“编码前置流程”：每次开始写代码前必须先阅读 `MEMORY.md` 并对齐项目状态，再进入实现。
  - 后端市场看板接口已完成：新增 `GET /api/market/overview`，并将主数据源切换为新浪财经（`stock_zh_index_spot_sina`），返回上证指数、深证成指、创业板指、沪深300 的实时点位、涨跌额与涨跌幅。
  - 后端市场看板辅助接口已完成：新增 `GET /api/market/temperature`（全市场温度计）与 `GET /api/market/sector-flows`（行业资金流向），均基于 AKShare 真实数据并带异常兜底。
  - 后端市场看板接口已植入终极断网兜底：当新浪数据源异常或解析失败时，自动回退硬编码演示大盘数据，保证接口持续返回 `code=200`。
  - 后端市场看板外部调用已增加超时保护（线程池 + 超时控制）：AKShare 超过阈值将主动中断等待并自动降级兜底，同时输出“检测到外部 API 响应缓慢，正在切换兜底数据”日志，便于排查 Pending 卡死问题。
  - 后端市场看板接口已增加 60 秒内存缓存：缓存命中时直接返回最近一次结果（含兜底结果），显著降低外部 API 访问频率与接口 Pending 风险。
  - Flask 本地启动已开启多线程模式（`threaded=True`），降低单请求阻塞导致整体不可用的风险。
  - 前端市场看板页已完成 `/api/market/overview` 联调：采用 `try...catch...finally` + Loading 闭环，请求成功渲染真实指数；请求失败时 `ElMessage.error` 提示并自动降级本地 Mock，保证页面不白屏。
  - 已修复市场看板 ECharts 白屏问题：严格分离“卡片快照数据（`marketCards`）”与“图表历史序列（`indexSeries`）”，避免将 `/api/market/overview` 的快照数据误用于 ECharts `series`，并保留图表 Mock 序列渲染。
  - 前端市场看板页已补齐 ECharts 渲染防御逻辑：`buildTrendChartOption` 新增空序列合法 Option 返回（含空坐标轴与“暂无走势数据”提示），并在 `fetchMarketOverview` 中加入 5 秒 `AbortController` 超时降级，进一步降低偶发白屏风险。
  - 基金分析页已移除实时输入触发请求，改为仅支持“点击获取数据 / 回车触发”，避免无效高频请求。
  - 基金分析页已移除手动数据源切换按钮，改为后端不可用时自动降级演示数据。
  - 基金分析页已修复图表崩溃问题：无论真实接口成功还是失败降级，都会显式注入合法的净值序列，避免 ECharts 读取到空/非法 series。
  - 基金分析页请求链路已补全异常拦截与 loading 闭环：空输入提示、HTTP/业务码异常兜底、请求结束后可靠关闭 loading。
  - 基金分析页已切换为优先消费后端返回的 `history` 时序数据渲染折线图；仅在 `history` 为空或请求失败时，才回退到保护性 Mock 序列。
  - 后端基金详情接口已新增：`GET /api/fund/detail/<code>`，复用基金基础信息能力并补充 `fundHolding` 字段（重仓股 Top10 + 行业分布）；持仓抓取失败或无披露时统一返回 `message="暂无持仓公开数据"`，避免前端空结构崩溃。
  - 后端 `fund_service.py` 已新增持仓分布服务函数：通过 AKShare 实时抓取并标准化基金持仓明细，聚合行业占比后返回稳定结构（`positions` / `industryDistribution` / `message`）。
  - 基金分析页左下角已新增“基金持仓与行业分布”区域：新增 `IndustryDonutChart.vue` 环形图组件，并展示重仓股 Top10 列表；当无持仓数据时统一展示“暂无持仓公开数据”。
  - 基金分析页布局已升级为 Grid：左侧三块（基础概况、净值曲线、持仓分布）与右侧 AI 报告区按 2:1 比例排布，视觉比例更协调。
  - 基金分析页数据请求已切换为 `/api/fund/detail/<code>`，统一消费详情接口字段，保持接口与页面功能对齐。
  - 后端大模型服务已新增多轮问答函数 `chat_with_fund_advisor`：将基金概况、重仓股和行业分布注入 System Prompt，并结合历史对话与用户新问题组装 messages 调用 DeepSeek。
  - 后端已新增多轮对话接口 `POST /api/fund/chat`：接收 `fundCode/history/message`，返回 `answer`，并增加参数校验与异常兜底。
  - 基金分析页右侧已升级为真实 Chat Stream：基金数据加载完成后自动将后端 `aiAnalysis` 作为首条 Assistant 消息；发送追问时展示“分析师正在思考...”占位，并调用 `/api/fund/chat` 获取真实回复。
  - 基金分析页对话区已实现自动滚动到底部与暗黑气泡样式优化，支持连续多轮上下文对话。
  - 基金 PK 页面已通过前端并发复用 `GET /api/fund/info/<code>` 完成真实数据接入：移除页面 Mock 基金数据生成逻辑，新增 `fetchPkFundsData` 并发请求、单基金失败隔离、Loading 闭环；指标对比表与净值对比图均改为消费真实 `data/history`，并以合并时间轴对齐多基金 `series`。
  - 基金 PK 页面已完成 UI 与数据打磨：修复页面级横向滚动（统一 `width: 100%` 与 `box-sizing: border-box`，限制外层 `overflow-x`）、修复深色主题下对比表格白底冲突（覆盖 Element Plus 表格变量与深度样式）、基金对比图 Y 轴开启 `scale: true`，并将多基金历史净值按 `globalDates`（去重+严格时间排序）映射为 `null` 断点，确保同一 X 轴日期严格对齐。
  - 前端全局样式已完成深色滚动条美化（`src/style.css`）：Webkit 滚动条宽高统一为 `8px`，轨道使用深色半透明，滑块采用圆角半透明并支持 Hover 加深；同时补充 Firefox `scrollbar-width`/`scrollbar-color` 兼容配置，确保基金 PK 等长页面滚动条视觉与深色主题一致。
  - 后端基金服务已接入基金名称查询：通过 AKShare 名称接口匹配真实中文简称，匹配失败时回退 `基金{code}`。
  - 后端基金基础信息接口已新增 `history` 时序数据：返回最近一段历史净值的 `dates` 与 `values` 平行数组，供前端折线图直接消费。
  - 后端历史净值序列已增加保护逻辑：若历史数据抓取或标准化失败，基础概况仍正常返回，`history` 回退为 `null`。
  - 后端基金名称查询增加内存缓存（30 分钟 TTL），避免每次请求全量拉取名称列表。
  - 后端自选基金持久化接口已完成：新增 `backend/api/watchlist.py`，提供 `GET /api/watchlist`、`POST /api/watchlist`、`DELETE /api/watchlist/<code>`，基于 SQLite `fund_watchlist` 表实现单用户模式（`demo_user`）增删查，并保持统一响应结构。
  - 前端自选 API 已切换真实后端：`src/api/watchlist.ts` 移除 localStorage + setTimeout Mock，改为通过 axios 调用 `GET/POST/DELETE /api/watchlist`，并按统一响应结构解析 `data.items` 供 Pinia Store 直接消费。
  - 前端自选跳转体验已优化：`Watchlist.vue` 点击基金行改为路由携带 `query.code` 跳转分析页；`FundAnalysisPage.vue` 在 `onMounted` 自动读取 `route.query.code`，自动回填输入框并触发查询。
  - 后端大模型基金诊断链路已切换真实调用：重写 `backend/services/llm_service.py`，通过 `.env` 的 `API_KEY`/`BASE_URL` 初始化 OpenAI 兼容客户端（`deepseek-v3.2`，15 秒超时，异常统一返回固定兜底文案）；`fund_service.py` 已新增 `aiAnalysis` 字段并调用 `generate_fund_diagnosis` 返回真实分析结果。
  - 后端基础工程初始化完成：
    - 分层目录 `api/services/utils/database` 建立完成。
    - 统一响应结构落地：`{"code": 200/400/500, "msg": "...", "data": ...}`。
    - 全局异常拦截落地（业务异常、外部服务异常、未知异常兜底）。
    - Flask CORS 配置完成（允许 `http://localhost:5173` 访问）。
    - 健康检查接口完成：`GET /api/health`。
    - SQLite 初始化脚本与基础模型模板完成。

- **进行中（规划方向）**
  - 正在搭建真实基金数据接口：基础概况与历史净值序列已接通，当前重点转向去除其余页面的 Mock 数据依赖，并继续补齐更多真实业务字段。
  - 大模型分析链路已完成基础可用版本（真实中转 API 调用 + 失败兜底）；下一步持续优化提示词模板、输出结构化与可观测日志。
  - 前后端联调：继续将其余页面中的 Mock 链路逐步切换为真实后端接口。

- **待办事项**
  - 将基金分析页中残留的保护性 Mock 图表序列进一步下沉或移除，最终仅保留“后端不可用时的页面级降级兜底”。
  - 新增基金查询、基金对比等核心业务 API。
  - 增加输入校验、参数边界校验与统一日志策略。
  - 增加后端单元测试与接口测试。
  - 完善 README 与接口文档。
  - 已新增《中期检查架构扫描报告.md》，基于当前仓库真实结构、前后端核心代码与联调状态整理出可直接用于 PPT / 报告撰写的详细阶段文档。

## 已知问题与特殊规范

- 基金分析页已接入真实后端接口，失败时自动降级演示数据；市场看板页的大盘指数卡片也已完成真实接口接入并保留前端降级兜底。
- 自选模块当前后端为单用户持久化模式（`demo_user`），待登录体系接入后再升级为多用户隔离存储。
- 所有后端接口必须统一返回结构，禁止返回裸异常。
- 第三方 API（AKShare、LLM）调用必须 `try...except` 显式兜底，避免 Flask 服务崩溃。
- 路由层与业务层严格解耦：复杂逻辑必须下沉到 `services/`。
- 禁止输出敏感信息（密钥、令牌、隐私、完整内部堆栈）到客户端。