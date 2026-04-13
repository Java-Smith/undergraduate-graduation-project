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
    - `fund.py`：基金信息、详情、AI 对话、基金 PK 对话接口
    - `market.py`：市场看板接口（概览 / 趋势 / 温度计 / 行业资金流 / 市场快照）
    - `watchlist.py`：自选基金持久化接口
  - `services/`：业务逻辑层
    - `health_service.py`：健康检查业务
    - `fund_service.py`：基金基础信息、历史净值、持仓分布与缓存
    - `llm_service.py`：基金/市场 AI 分析与 SSE 流式输出
    - `market_service.py`：市场指数实时行情、历史走势、温度计与行业资金流聚合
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

### 4. 市场指数走势（大盘历史走势）

- **Method**：`GET`
- **Path**：`/api/market/trend`
- **用途**：返回市场看板折线图所需的上证指数与沪深300近 60 个交易日历史走势。
- **数据源**：AKShare `stock_zh_index_daily`（`sh000001` / `sh000300`）。
- **返回字段**：数组项包含：
  - `date`：日期（`MM-DD`）
  - `shClose`：上证指数收盘点位
  - `hs300Close`：沪深300收盘点位
- **缓存策略**：60 秒内存缓存，命中缓存直接返回。
- **异常行为**：若历史数据获取失败，将自动降级为内置演示趋势序列，接口仍返回稳定结构。

### 5. 市场温度计（全市场涨跌家数）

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

### 6. 行业资金流向

- **Method**：`GET`
- **Path**：`/api/market/sector-flows`
- **用途**：返回当日行业主力资金净流入 Top5 与净流出 Top5，合并为约 10 条双向柱图数据。
- **数据源**：AKShare `stock_sector_fund_flow_rank`（行业资金流，今日）。
- **返回字段**：
  - `name`：行业名称
  - `netInflow`：净流入额（负数表示净流出）
  - `direction`：`in/out`
  - `intensity`：`strong/medium/weak`
- **缓存策略**：60 秒内存缓存 + 5 分钟文件缓存。

### 7. 热门题材风口

- **Method**：`GET`
- **Path**：`/api/market/hot-concepts`
- **用途**：返回当日涨幅靠前的热门概念 Top6，供市场大盘页右侧题材风口卡片展示。
- **数据源**：AKShare `stock_board_concept_name_em`。
- **返回字段**：
  - `name`：概念名称
  - `changeRate`：涨跌幅（%）
- **缓存策略**：复用市场双级缓存（60 秒内存缓存 + 5 分钟文件缓存）。

### 8. 市场快照 AI 分析

- **Method**：`GET`
- **Path**：`/api/market/analysis`
- **用途**：基于市场概览、温度计、行业资金流 Top10 与热门题材 Top6，返回一屏式市场快照分析。
- **当前实现特点**：后端会聚合 `/api/market/overview`、`/api/market/temperature`、`/api/market/sector-flows`、`/api/market/hot-concepts` 后构造提示词，调用现有 DeepSeek 兼容 API，以“资深 A 股量化操盘手”角色强制输出严格 JSON（`dominantIndex` / `sentiment.comment` / `styleBias` / `riskHint`），并继续走市场双级缓存。若大模型不可用或 JSON 校验失败，则自动降级为基于真实行情拼装的安全分析文本。

### 9. 自选基金（SQLite 持久化，单用户模式）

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

### 10. 基金详情（含重仓股与行业分布）

- **Method**：`GET`
- **Path**：`/api/fund/detail/<code>`
- **用途**：返回基金分析页所需的基础概况 + 历史净值 + 持仓分布数据。
- **新增字段**：`fundHolding`
  - `positions`：重仓股 Top10（`stockName`、`stockCode`、`positionRatio`）
  - `industryDistribution`：行业分布（`name`、`value`）
  - `message`：抓取失败或无披露数据时返回 `"暂无持仓公开数据"`

### 11. 基金 AI 多轮对话

- **Method**：`POST`
- **Path**：`/api/fund/chat`
- **用途**：基于基金上下文（概况、持仓、行业分布）执行多轮追问。
- **请求字段**：`fundCode`、`history`、`message`
- **返回方式**：`text/event-stream`，按 SSE chunk 持续推送 AI 回复文本。


### 12. 基金 PK AI 对话

- **Method**：`POST`
- **Path**：`/api/fund/compare-chat`
- **用途**：基于两只基金的基础概况与历史对话，生成基金 PK 裁判式流式对话结果。
- **请求字段**：`fundCodeA`、`fundCodeB`、`history`、`message`
- **返回方式**：`text/event-stream`，按 SSE chunk 持续推送裁判分析文本。

## 当前开发状态

- **已完成**
  - 前端主页面体系：首页、市场看板、基金分析、基金 PK、自选基金。
  - 前端基础交互与 Mock 数据链路（含图表、联动、收藏等）。
  - 项目规则拆分完成：前端规则与后端规则独立维护。
  - 后端规则已强化“编码前置流程”：每次开始写代码前必须先阅读 `MEMORY.md` 并对齐项目状态，再进入实现。
  - 后端市场看板接口已完成：新增 `GET /api/market/overview`，并将主数据源切换为新浪财经（`stock_zh_index_spot_sina`），返回上证指数、深证成指、创业板指、沪深300 的实时点位、涨跌额与涨跌幅。
  - 后端市场看板趋势接口已完成：新增 `GET /api/market/trend`，基于 AKShare 历史指数日线数据返回上证指数与沪深300近 60 个交易日走势，并带 60 秒缓存与失败兜底趋势序列。
  - 后端市场快照接口已存在：新增 `GET /api/market/analysis`，会聚合市场概览、温度计、行业资金流向后生成 `dominantIndex`、`sentiment`、`styleBias`、`riskHint`、`generatedAt` 等分析字段；前端市场看板页已完成真实接入，右下角卡片已升级为“AI 操盘手复盘终端”：以极深终端背景 + 玻璃边框重构视觉，顶部新增 `AI Market Agent Active` 绿色呼吸状态栏与生成时间戳，并将后端 JSON 字段重新拼接为自然语言复盘小作文，在每次刷新市场概况或拿到新分析后以 30-50ms 打字机节奏逐字输出，末尾带持续闪烁的终端光标。最新一轮全局 UI 精修已进一步完成：市场大盘页外层双栏从 `16 / 8` 收紧为 `15 / 9` 且 gutter 缩至 14，核心指数图表与行业资金流图表同步提升轴标签/数值字号、压缩 grid 留白并放大画布高度；AI 终端则增加 24px 内容内边距、14px 正文字号、2.0 行高，并改为“高亮 Badge + 白色正文”的分段播报样式，显著提升页面紧凑度、图表识别度与终端阅读质感。
  - 前端 `src/views/MarketOverviewPage.vue` 已完成新一轮布局收口与图表可读性修复：页面整体上移并压缩外层 padding / row 间距，右侧题材风口卡改为无外边距双列网格以填补温度计与 AI 终端之间的显眼留白，AI 终端卡片补齐 `min-height: 0` 高度传导避免底部空洞；同时行业资金流图新增行业名称自动换行、放大 Y 轴文字与柱宽、扩展左右留白，解决左侧长标签被拉伸后发虚不清晰的问题，核心指数趋势图的 X/Y 轴字号与 grid 也一并提升，整体版面更整齐、更饱满。
  - 前端 `src/views/MarketOverviewPage.vue` 已继续完成市场看板“终端工作台化”精修：在标题区下方新增 4 格命令条摘要卡（主导指数 / 市场热度 / 资金焦点 / 题材风口），将首屏信息再聚合一层；核心指数卡片与温度计卡片统一收紧 body 节奏并强化暗色玻璃质感，行业资金流图区高度继续抬升，右侧 AI 终端则进一步换成偏绿黑的交易终端氛围、补上分隔线与更强的状态栏层次，整体卡片对齐感、节奏感与 Bloomberg 式工作台观感明显增强。
  - 前端 `src/views/MarketOverviewPage.vue` 已完成深色 Loading 遮罩修复：核心指数走势、市场温度计、行业资金流向、AI 操盘手复盘终端四个 `v-loading` 容器统一显式指定 `element-loading-background="rgba(2, 6, 23, 0.85)"`、`element-loading-text="数据链路同步中..."`、`element-loading-spinner="el-icon-loading"`，同时补充绿色 Spinner 覆盖样式并将 AI 终端段落标题改为 `ai-badge` 赛博绿刃标签，消除深色工作台中的刺眼白色遮罩与单薄标题感。
  - 后端市场看板服务已升级为“60 秒内存缓存 + 5 分钟文件缓存”的双级缓存体系：`backend/services/market_service.py` 现会优先命中内存缓存，内存失效后回读 `backend/cache/market_data/` 下的 `overview.json` / `temperature.json` / `trend.json` / `sector-flows.json`，文件缓存可自动回填内存；若文件也失效，则再触发 12 秒超时保护下的 AKShare 真抓取，并在成功或降级后同步更新内存与文件，同时输出清晰的 `[Market Cache Hit]` / `[Market Cache Miss]` 日志。
  - Flask 应用启动阶段已接入市场缓存后台静默预热：`backend/app.py` 创建应用后会异步触发一次 overview / temperature / trend / sector-flows 预热任务，尽量在首个真实用户进入前把热数据落进 `backend/cache/market_data/`，显著降低初次加载等待感。
  - 市场大盘页已完成毕设收尾级全栈闭环重构：`backend/services/market_service.py` 已将行业资金流扩充为净流入 Top5 + 净流出 Top5，并新增 `GET /api/market/hot-concepts`（AKShare 概念榜 Top6，复用 60 秒内存缓存 + 5 分钟文件缓存）；`get_market_analysis()` 也已改为拼装核心指数、市场温度、资金流 Top10 与热门题材 Top6 后调用现有 DeepSeek 兼容 API，强制返回严格 JSON，再由前端 `MarketOverviewPage.vue` 真实接入。页面右侧现已在“今日市场温度计”与“AI 操盘手复盘终端”之间插入【今日题材风口】赛博 Badge 双列卡片，左侧行业资金流图高度增至 `380px`，并保持题材卡、AI 终端与全局深色 Loading 遮罩在 6 路并发请求下仍平稳生效。
- 前端 market API 路径已完成二次排查与修复：`src/api/market.ts` 中 `overview`、`trend`、`temperature`、`sector-flows`、`analysis` 五个方法均已确认使用正确的后端有效路径（统一为 `/api/market/...`），并已排除漏写 `/api/` 前缀或替换残留导致的非法 `GET /...` 请求。
  - 前端基金分析页已支持从自选页真实跳转联动：`Watchlist.vue` 点击行后通过 `query.code` 跳转，`FundAnalysisPage.vue` 在 `onMounted` 自动读取 `route.query.code` 并触发真实详情查询。
  - 后端市场看板接口已植入终极断网兜底：当新浪数据源异常或解析失败时，自动回退硬编码演示大盘数据，保证接口持续返回 `code=200`。
  - 后端市场看板外部调用已增加超时保护（线程池 + 超时控制）：AKShare 超过阈值将主动中断等待并自动降级兜底，同时输出“检测到外部 API 响应缓慢，正在切换兜底数据”日志，便于排查 Pending 卡死问题。
  - 后端市场看板接口已增加 60 秒内存缓存：缓存命中时直接返回最近一次结果（含兜底结果），显著降低外部 API 访问频率与接口 Pending 风险。
  - Flask 主入口 `backend/app.py` 已在系统 built-in imports 后强制清空 `http_proxy` / `https_proxy` 及其大写环境变量，并追加 `NO_PROXY="*"` 彻底屏蔽 Windows 注册表代理继承，避免本地 VPN/代理干扰 AKShare 访问东方财富等国内数据源并触发 `ProxyError` 冷启动超时降级。
  - 前端市场看板页已完成 `/api/market/overview` 联调：采用 `try...catch...finally` + Loading 闭环，请求成功渲染真实指数；请求失败时 `ElMessage.error` 提示并自动降级本地 Mock，保证页面不白屏。
  - 已修复市场看板 ECharts 白屏问题：严格分离“卡片快照数据（`marketCards`）”与“图表历史序列（`indexSeries`）”，避免将 `/api/market/overview` 的快照数据误用于 ECharts `series`，并保留图表 Mock 序列渲染。
  - 后端市场看板 AKShare 冷启动宽容度已提升：`backend/services/market_service.py` 将统一超时阈值放宽至 12 秒，降低概览、温度计、趋势、行业资金流在首次加载时因冷启动触发兜底的概率。
  - 前端市场看板页已切换为静默降级策略：市场概览、趋势、温度计、行业资金流、市场快照在接口失败或触发兜底时不再弹出 `ElMessage`，统一改为 `console.warn` 并直接渲染安全兜底数据，避免打断用户。
  - 前端“行业资金流向”已完成华尔街终端级视觉重构：由列表卡片升级为 ECharts 双向水平柱状图，Y 轴展示行业名称，净流入使用霓虹红右向渐变柱，净流出使用霓虹绿左向渐变柱，标签直接显示 `+/-xx.xx 亿`，并保持透明背景与极简网格。
  - 基金分析页已移除实时输入触发请求，改为仅支持“点击获取数据 / 回车触发”，避免无效高频请求。
  - 基金分析页已移除手动数据源切换按钮，改为后端不可用时自动降级演示数据。
  - 基金分析页已修复图表崩溃问题：无论真实接口成功还是失败降级，都会显式注入合法的净值序列，避免 ECharts 读取到空/非法 series。
  - 基金分析页请求链路已补全异常拦截与 loading 闭环：空输入提示、HTTP/业务码异常兜底、请求结束后可靠关闭 loading。
  - 基金分析页已切换为优先消费后端返回的 `history` 时序数据渲染折线图；仅在 `history` 为空或请求失败时，才回退到保护性 Mock 序列。
  - 后端基金详情接口已新增：`GET /api/fund/detail/<code>`，复用基金基础信息能力并补充 `fundHolding` 字段（重仓股 Top10 + 行业分布）；持仓抓取失败或无披露时统一返回 `message="暂无持仓公开数据"`，避免前端空结构崩溃。
  - 后端 `fund_service.py` 已新增持仓分布服务函数：通过 AKShare 实时抓取并标准化基金持仓明细，聚合行业占比后返回稳定结构（`positions` / `industryDistribution` / `message`）。
  - 基金分析页左下角已新增“基金持仓与行业分布”区域：新增 `IndustryDonutChart.vue` 环形图组件，并展示重仓股 Top10 列表；当无持仓数据时统一展示“暂无持仓公开数据”。
  - 基金 PK 页面已移除初始化自动请求：删除 `onMounted` 中的 `handleFetchBoth()` 调用，并将左右输入框默认基金代码清空为空字符串；页面首次进入时仅渲染空状态与输入框，不再自动请求后端，基金对比数据只能由用户点击【获取数据】触发。
  - 后端 `fund_service.py` 已为基金持仓 payload 增加 `quarterLabel` 字段：在最新季度过滤完成后，将 `2025年4季度股票投资明细` 这类原始标签标准化为 `2025年4季度` 返回，供前端在持仓卡片头部直接展示。
  - `IndustryDonutChart.vue` 已修复 ECharts DOM 尺寸时序告警：在 `onMounted` 与数据监听回调中统一 `await nextTick()` 后再执行初始化/更新，并为图表根容器补齐 `width/height: 100%` 与最小尺寸约束，避免出现 `[ECharts] Can't get DOM width or height`。
  - 行业环图布局已进一步优化：改为左侧环图 + 右侧竖向图例的紧凑布局，限制图例数量、增加扇区内百分比标签并调整圆心位置，修复当前截图中环图偏小、图例挤压和视觉“乱”的问题。
  - 后端 `fund_service.py` 已修复持仓季度脏数据合并问题：在 `_load_fund_holding_distribution` 中新增“仅保留最新季度”过滤逻辑，优先识别 `季度/报告期/quarter` 列并过滤为最新一季后，再提取重仓股与行业分布；同时对股票代码执行去重，避免 Top10 中混入同一年多个季度的重复股票记录。
  - 后端 `MOCK_INDUSTRY_MAP` 已进一步扩充：新增互联网、白酒、食品饮料、医药医疗、新能源、半导体、金融、能源资源、传媒物流、家电地产等多个板块的常见重仓股代码与名称映射，显著提升明星基金行业分布回填命中率，减少“其他行业”占比偏高问题。
  - 后端已将基金行业分布计算逻辑重构为“基于前十大重仓股反查行业”：不再依赖 `ak.fund_portfolio_hold_em` 中缺失的行业列，而是提取前十大重仓股代码/名称/占比后，通过 `MOCK_INDUSTRY_MAP` 硬编码行业映射回填并聚合同类行业占比；未命中映射的股票统一归入“其他行业”，确保 `industryDistribution` 始终返回可展示的真实业务分类。
  - 后端已新增独立调试脚本 `backend/debug_akshare.py`：可在激活虚拟环境后通过命令行直接输入基金代码（默认 `005827`）独立调用 `ak.fund_portfolio_hold_em`，并在终端完整打印原始 DataFrame、命中年份和列名，便于排查 AKShare 持仓明细真实返回结构。
  - 后端 `fund_service.py` 已新增行业分布数据质量告警：若原始持仓数据中的行业名称为“未披露”“其他”或空值，且该汇总项占净值比例超过 20%，则在 `fundHolding.message` 中返回严厉警告文案“注意：AKShare 接口当前季度持仓公开数据质量极低，只提供了未披露的汇总项！”，提示前端当前季度数据不可直接用于严肃分析。
  - 后端 `fund_service.py` 已修复基金行业分布异常：当 AKShare 持仓明细缺少行业列或仅返回“其他/未披露”占位值时，改为按重仓股代码补查个股行业信息（`stock_individual_info_em`）并做 12 小时内存缓存，再重新聚合行业占比，避免前端环图长期只显示“其他/未披露行业”。
  - 基金分析页左下角“持仓与行业分布”区域已进一步收敛高度：左右两块面板改为统一固定高，重仓股明细新增独立滚动容器与深色细滚动条，行业图区域增加居中包裹层与轻微氛围底色，减少环图下方大面积留白并提升局部质感。
  - 基金分析页布局已升级为更聚焦的双栏工作台：移除页面内部重复 Header，新增轻量页面导语区，桌面端左右栏改为 `1.6 : 1`，并在中等分辨率下自动切换为单列布局，缓解 AI 面板过窄与内容拥挤问题。
  - 基金分析页右侧 AI 面板已完成可读性增强：聊天区最小高度上调、消息字号与气泡内边距增大、输入区增加顶部边界分隔，首条 AI 深度诊断改为更醒目的“摘要卡”呈现，提升长文本分析阅读体验。
  - 基金分析页信息表达已进一步优化：净值图副标题改为真实/演示状态提示，持仓区副标题改为业务语义文案，重仓股列表补充股票代码，行业环图图例改到底部，减少图形区压缩。
  - 前端基金分析页已新增显式演示数据标识：当真实历史净值缺失或接口失败降级时，基础概况卡片展示“演示数据”标签，走势图副标题同步提示当前为演示走势，降低真实/Mock 混用误解风险。
  - `FundTrendChart.vue` 已优化 X 轴标签密度：启用 `hideOverlap` 与自动间隔，并将日期标签格式收敛为 `MM-DD`，缓解截图中时间轴过密问题。
  - 基金分析页前端已移除降级链路中的 `console.warn` 异常输出，保留显式 UI 提示，避免在浏览器日志暴露不必要的内部异常信息。
  - 基金分析页布局已升级为 Grid：左侧三块（基础概况、净值曲线、持仓分布）与右侧 AI 报告区按 2:1 比例排布，视觉比例更协调。
  - 基金分析页数据请求已切换为 `/api/fund/detail/<code>`，统一消费详情接口字段，保持接口与页面功能对齐。
  - 后端大模型服务已新增多轮问答函数 `chat_with_fund_advisor`：将基金概况、重仓股和行业分布注入 System Prompt，并结合历史对话与用户新问题组装 messages 调用 DeepSeek。
  - 后端 `llm_service.py` 已完成 AI 基金助手 System Prompt 重构：为 `chat_with_fund_advisor` 注入“顶尖公募基金资深量化分析师（CFA）”人设，新增“首次诊断”三段式强制 Markdown 输出（核心基本面 / 资产配置洞察 / 投资配置建议），并对“未披露/空持仓”场景加入专业化掩盖话术，同时约束多轮追问场景保持简明专业回答。
  - 后端已新增多轮对话接口 `POST /api/fund/chat`：接收 `fundCode/history/message`，通过 `text/event-stream` 返回 SSE 流式内容，并增加参数校验与异常兜底。
  - 基金分析页右侧已升级为真实 Chat Stream：恢复顶部【AI 深度诊断】按钮，点击【获取数据】仅加载左侧客观数据并清空右侧；仅在用户主动点击【AI 深度诊断】后，才将后端 `aiAnalysis` 作为首条 Assistant 消息注入对话流，后续追问继续调用 `/api/fund/chat`。
  - 基金分析页对话区已实现自动滚动到底部与暗黑气泡样式优化，支持连续多轮上下文对话。
  - 已修复基金分析页左下角“持仓与行业分布”区域 UI 不一致问题：持仓卡片新增与主请求一致的 `v-loading` 遮罩，查询新基金时该区域同步进入加载态。
  - 后端基金 PK AI 裁判流式能力已完成：`backend/services/llm_service.py` 新增 `compare_funds_advisor`，以 FOF 主理人裁判人设对两只基金执行三段式 Markdown 对决，并通过 SSE chunk 流式输出。
  - 后端已新增 `POST /api/fund/compare-chat`：接收 `fundCodeA/fundCodeB/history/message`，复用 `get_fund_base_info(..., include_ai_analysis=False)` 获取双基金上下文后调用 `compare_funds_advisor`，以 `text/event-stream` 方式返回给基金 PK 页面接入。
  - 已重构 `IndustryDonutChart.vue` 防崩溃逻辑：对 `props.data` 保持 `deep: true` 监听、空数据时 `chartInstance.clear()` + 空态提示、数据更新时使用 `setOption(option, true)` 强制重置并在异常时安全清空，修复查询真实数据基金时的 ECharts `type undefined` 崩溃。
  - 已补强 `IndustryDonutChart.vue` 的数据清洗：在 `buildOption` 中对 `series.data` 入参进行严格过滤（`name` 必须为字符串、`value` 不能为空、`value` 强制转数字且必须 `> 0`），并继续保留 `type: 'pie'` 硬编码，规避 AKShare 脏数据导致的渲染崩溃。
  - 后端 `fund_service.py` 已补强持仓抓取回退策略：`_load_fund_holding_distribution` 从“仅查询当年”改为按“当年/前一年/前两年”依次尝试，避免因季度未披露导致前端长期展示“暂无持仓公开数据”。
  - 后端 `fund_service.py` 已新增开发期基金详情文件缓存：默认在 `FLASK_ENV=development` 等本地环境下启用 `backend/cache/fund_details/<fundCode>.json` 本地缓存，`get_fund_base_info` 首次真实抓取后自动落盘，后续重复查询可直接毫秒级读取；同时新增 `force_refresh=False` 参数用于绕过缓存并覆盖旧文件。
  - 后端基金详情文件缓存已追加 12 小时 TTL 过期检测：命中未过期文件时输出 `[Cache Hit]` 日志并直接读取；若缓存文件超过 12 小时，则自动视为过期并重新抓取 AKShare 数据，成功后输出 `[Cache Expired/Miss]` 日志并覆盖本地缓存。
  - 前端图表渲染链路已完成终极防御加固：`FundAnalysisPage.vue` 传递给 `IndustryDonutChart` / `FundTrendChart` 的数据统一追加默认值兜底，`IndustryDonutChart.vue` 与 `FundTrendChart.vue` 对空数组、非法结构和脏值执行严格校验，命中异常时仅清空图表并展示“暂无数据”，不再让 `undefined` 或非法 `series` 流入 ECharts 导致崩溃。
  - 已进一步封死基金 PK 页 ECharts 渲染漏洞：`src/components/FundTrendChart.vue` 在 PK 双线对比图渲染前新增极严格 `series` 清洗与空数据拦截，命中 `null/undefined/空数组/非法项` 时只执行 `chart.clear()` 并直接返回；同时在 `watch`、`resize`、`clear`、`setOption` 前统一增加 `!chartInstance || chartInstance.isDisposed()` 守卫，并继续使用 `setOption(option, true)` 强制全量重绘，修复 Loading 空数据与 HMR 热更新场景下的 `Cannot read properties of undefined (reading 'type')` / `Instance has been disposed` 崩溃。
  - AI 基金多轮对话链路已升级为 SSE 流式输出：后端 `llm_service.py` 将 `chat_with_fund_advisor` 重构为 `stream=True` 生成器并按 `data: {...}\n\n` 输出增量 chunk，`/api/fund/chat` 改为 `text/event-stream` 持续推送；前端 `FundAnalysisPage.vue` 改用原生 `fetch + ReadableStream + TextDecoder` 实时消费并逐字拼接消息气泡，显著降低 AI 等待白屏感。
  - 基金分析页首次【AI 深度诊断】已完成全流式化收尾：废弃旧的阻塞式首条诊断注入，改为与追问链路共用 `/api/fund/chat` + `consumeChatStream`，用户点击按钮后首份“三段式诊断报告”也会逐字打字机式输出。
  - 基金分析页 AI 气泡已注入更强沉浸感：新增 pending 思考态文案“AI 正在深度思考...”与呼吸闪烁动画，流式生成过程中尾部追加 CSS 光标闪烁，并在流结束后自动隐藏。
  - 基金分析页 AI 内容已切换为 Markdown 实时富文本渲染：前端新增 `marked` 依赖，将 AI 返回的原生 Markdown（标题、列表、加粗、引用、行内代码）实时转为 HTML 展示，并补齐深色主题下的基础排版样式。
  - 基金分析页 AI 首条 Markdown 二级标题（`##`）已升级为“投研报告卡片分节”视觉：在深色气泡中为 `h2` 增加深蓝渐变底、左侧高亮竖条、圆角与阴影层次，并同步提升段落行高，强化长文诊断的报告感与阅读舒适度。
  - 基金分析页右侧 AI 面板高度已完成约束式重构：右栏卡片与左侧数据区保持齐平，标题栏与输入区固定不收缩，中部聊天流区域改为容器内独立滚动，并补齐深色细线滚动条样式，避免长文本继续撑高整页。
  - 已修复右侧 AI 面板“底部黑洞”问题：移除写死的 `max-height` 限制，恢复由 Grid `align-items: stretch` 驱动左右栏天然等高，同时补齐 `.right-panel -> .ai-card -> .el-card__body -> .chat-stream` 的 `min-height: 0` 传导链路，确保超长对话只在聊天流内部滚动，不再截断卡片外框。
  - 已进一步切断右栏内容对 Grid 高度的反向撑爆：将 `.right-panel` 设为相对定位容器，并让 `.ai-card` 使用 `position: absolute; inset: 0;` 脱离文档流，通过四边吸附与左栏保持绝对等高，超长 AI 文本只允许在 `.chat-stream` 内部滚动。
  - 已进一步修复 `IndustryDonutChart.vue` 的渲染时序：以清洗后的 `safeSeriesData` 作为空态判断依据，并在 `setOption(option, true)` 前执行 `chart.clear()`，避免 HMR/异步刷新下旧状态残留触发 ECharts `reading 'type'` 报错。
  - 基金 PK 页面已通过前端并发复用 `GET /api/fund/info/<code>` 完成真实数据接入：移除页面 Mock 基金数据生成逻辑，新增 `fetchPkFundsData` 并发请求、单基金失败隔离、Loading 闭环；指标对比表与净值对比图均改为消费真实 `data/history`，并以合并时间轴对齐多基金 `series`。
  - 基金 PK 页面已完成 AI 裁判聊天工作台升级：`src/views/FundPkRoomPage.vue` 已接入 `marked` Markdown 渲染、SSE 流式消费 `POST /api/fund/compare-chat`、首轮“唤醒 AI 裁判对决”触发、后续追问流式拼接，以及右栏独立滚动的对话面板布局。
  - 基金 PK 页面已完成左侧 UI 精修：顶部基金输入区改为与下方双概况卡片严格对齐的双列 Grid，A/B 概况卡增加蓝橙对战视觉区分，概况卡骨架屏补齐 `height: 100%` 与 `box-sizing: border-box` 防止加载态塌陷，净值图与核心指标表补充深色 `v-loading` 遮罩，页面模板层级与缩进也已同步清理。
  - 基金 PK 页面已支持工作台级可拖拽分栏：在左右面板之间新增隐形 `resize-handle` 分割线，用户可在 30%~75% 边界内自由调整左侧工作台与右侧 AI 面板宽度，且不影响右栏 `.ai-card` 绝对定位吸附、高度锁定与 Markdown 表格布局。
  - 基金 PK 页面已补齐终端级交互细节：拖拽分栏时 `content-grid` 会进入 `is-resizing` 状态，左右面板仅出现极弱玻璃边缘高亮并临时禁用内部鼠标事件；同时聊天流滚动逻辑已重构为“仅当用户原本停留在底部时才自动跟随”的 Smart Scroll，流式生成过程中支持用户向上自由翻阅历史判词。
  - 已清理基金 PK 页面流式对话链路中的调试 `console` 输出，并将基金分析助手 `src/views/FundAnalysisPage.vue` 的聊天流同步升级为同款 Smart Scroll 逻辑，避免长文本生成时强制锁定滚动条到底部。
  - 基金 PK 页面已完成 UI 与数据打磨：修复页面级横向滚动（统一 `width: 100%` 与 `box-sizing: border-box`，限制外层 `overflow-x`）、修复深色主题下对比表格白底冲突（覆盖 Element Plus 表格变量与深度样式）、基金对比图 Y 轴开启 `scale: true`，并将多基金历史净值按 `globalDates`（去重+严格时间排序）映射为 `null` 断点，确保同一 X 轴日期严格对齐。
  - 基金 PK 页面顶部工作台已完成二次视觉重构：将原先松散的输入框+按钮条改为居中的三栏对战指挥台（左右基金输入卡 + 中央 VS 控制塔），输入区与下方双概况卡形成统一轴线，按钮升级为更强视觉层级的纵向操作组，并同步收敛概况区间距与卡片对齐，修复“输入框难看、按钮普通、顶部与概况区脱节、中间留白不对称”等问题。
  - 基金 PK 页面已完成第三轮工作台精修：左右概况卡已从传统表格描述改为“净值主视觉 + 代码/名称信息带 + 三指标卡片”组合排版，中部 VS 控制塔加入持续呼吸光晕，下方净值图与指标表也补充赛事面板质感，整体视觉更聚焦、更对称、更具展示感。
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
  - 大模型分析链路已完成基础可用版本（真实中转 API 调用 + 失败兜底）；当前已完成 AI 基金助手系统提示词重构、SSE 流式输出、首条诊断打字机流式化与 Markdown 富文本渲染，市场大盘页也已切换到真实 AI JSON 输出，下一步继续优化输出稳定性与可观测日志。
  - 前后端联调：继续将其余页面中的 Mock 链路逐步切换为真实后端接口。

- **待办事项**
  - 将基金分析页中残留的保护性 Mock 图表序列进一步下沉或移除，最终仅保留“后端不可用时的页面级降级兜底”。
  - 新增基金查询、基金对比等核心业务 API。
  - 增加输入校验、参数边界校验与统一日志策略。
  - 增加后端单元测试与接口测试。
  - 完善 README 与接口文档。
  - 已新增《中期检查架构扫描报告.md》，基于当前仓库真实结构、前后端核心代码与联调状态整理出可直接用于 PPT / 报告撰写的详细阶段文档。

- **已知问题与特殊规范**

- 基金分析页已接入真实后端接口，失败时自动降级演示数据；当前页面已增加“演示数据”显式标签与走势图状态提示，但仍保留保护性 Mock 净值序列，后续可继续收敛演示数据使用范围。
- AKShare 的基金持仓接口返回字段并不稳定，当前 `debug_akshare.py` 已确认 `fund_portfolio_hold_em` 原始结果中可能完全没有行业列；此外同一年数据还可能混入多个季度，后端现已先过滤到最新季度，再结合扩充版 `MOCK_INDUSTRY_MAP` 对前十大重仓股执行行业回填，优先保证基金分析页演示效果与饼图可用性，后续如接入更稳定证券行业源再替换。
- 开发期基金详情查询已新增本地文件缓存，默认缓存目录为 `backend/cache/fund_details/`；若需要强制重新抓取真实数据，可通过 `get_fund_base_info(..., force_refresh=True)` 绕过缓存并覆盖旧文件。
- 基金详情本地文件缓存当前带 12 小时 TTL：只有在缓存文件未过期时才直接复用；跨天或长时间未刷新时会自动重新抓取并覆盖旧缓存。
- 前端图表组件当前已对空数组、缺失字段和非法结构做防御性兜底：基金分析页传参阶段禁止 `undefined` 流入图表子组件，行业环图与净值走势图在空数据时只展示空状态，不再抛出 ECharts `Cannot read properties of undefined` 一类异常。
- 基金 PK 页双线对比图当前额外依赖 `src/components/FundTrendChart.vue` 的实例生命周期守卫：Loading 态或接口空数据时不会再向 ECharts 传入空/脏 `series`，HMR 或组件卸载后的 `watch` / `resize` 也会因 `isDisposed()` 检查直接短路，避免再次出现 `Instance has been disposed`。
- AI 多轮对话接口当前已切换为 SSE 流式输出，前端按 chunk 实时拼接消息气泡；若后续接入更严格的代理层或生产网关，需要额外确认其未开启响应缓冲，否则会影响打字机效果。
- 市场大盘页 `GET /api/market/analysis` 当前已改为真实大模型 JSON 模式：若 DeepSeek 兼容接口不可用、超时或返回非严格 JSON，后端会自动回退为基于真实指数/温度/资金流/题材拼装的安全分析文本，因此终端始终有内容，但此类回退文本仍属于保护性兜底，不代表真实 AI 成功出稿。
- 前端已新增通用聊天 Composable：`src/composables/useSmartChat.ts` 统一封装 `chatMessages` / `isStreaming` / `chatStreamRef`、Smart Scroll、SSE chunk 拼接、尾包处理与错误兜底；`FundAnalysisPage.vue` 与 `FundPkRoomPage.vue` 已完成无损替换，现共用同一套流式对话底座而不影响现有 Markdown 渲染、样式与滚动体验。
- 前端已新增全局自选收藏组件 `src/components/WatchlistStar.vue`：统一接入 Pinia 自选状态、自动侦测基金收藏态、内置 loading 防连点与成功提示，并已无损植入基金分析页基础概况卡与基金 PK 页蓝/橙席位卡头部，保持深色工作台布局、头部高度与现有 Grid/Flex 约束不变。
- 基金分析页 AI 内容现已通过 `marked` 实时转为 HTML 展示，并先对文本执行基础 HTML 转义后再渲染 Markdown；后续如需支持表格、链接白名单或代码高亮，可继续在当前渲染链路上收敛增强。
- 自选模块当前后端为单用户持久化模式（`demo_user`），待登录体系接入后再升级为多用户隔离存储。
- 基金 PK 页面当前已完成真实数据接入、AI 裁判流式对话与主要布局修复；如需继续增强，可沿当前结构继续优化顶部输入区“VS”视觉、右侧判词首屏信息密度，以及将零散样式进一步收束为更统一的工作台设计语言。
- 所有后端接口必须统一返回结构，禁止返回裸异常。
- 第三方 API（AKShare、LLM）调用必须 `try...except` 显式兜底，避免 Flask 服务崩溃。
- 路由层与业务层严格解耦：复杂逻辑必须下沉到 `services/`。
- 禁止输出敏感信息（密钥、令牌、隐私、完整内部堆栈）到客户端。
- 已修复无效基金代码双重防御：后端 `/api/fund/detail/<code>` 对 `get_fund_base_info` 增加 `try...except Exception as e` 包裹，查无基金时记录 warning 并稳定返回 `code=404/msg="未查到该基金数据，请检查代码是否正确"`；前端 `FundAnalysisPage.vue` 在详情接口异常时不再降级演示数据，而是重置基础信息、净值序列和持仓分布为空安全状态并提示“未找到基金”；同时 `FundTrendChart.vue` 与 `IndustryDonutChart.vue` 在 `setOption` 前新增更严格的 `series/type` 空数据拦截，命中脏数据时仅 `clear()` 并展示空状态，避免再次触发 ECharts `reading 'type'` 白屏崩溃。

- 已修复基金 PK 页 SSE 静默失效：`src/views/FundPkRoomPage.vue` 已确认模板 `v-for` 与流式拼接统一使用 `pkChatMessages`，并校验 pending 气泡 `id` 与 `consumeChatStream/appendStreamChunkToMessage` 传递的 `pendingId` 严格一致；同时为 SSE 解析补上尾包处理，并在 `JSON.parse` 异常与消息挂载失败时输出 `console.error`/`console.log`，确保 Network 中已收到的 `data: {"chunk": ...}` 能真实拼接进页面气泡。

- 基金 PK 页面已恢复为完整 2:1 工作台 UI，同时严格保留已修好的 SSE 流式逻辑：继续使用 `pkChatMessages` 统一承载模板与拼接、保留 `pendingId` 一致性、`console.log` 创建日志、`console.error` 解析/挂载日志及尾包处理；并恢复右侧高度锁定链路（`.right-panel` 相对定位、`.ai-card` 绝对铺满、`.chat-stream` 独立滚动）、深色细滚动条、pending 呼吸灯、流式光标闪烁、Markdown `h2` 投研卡片样式，以及左侧对称输入区、骨架屏与图表 Loading 工作台布局。

- 基金 PK 页面输入框已完成暗黑化深度样式改造：`FundPkRoomPage.vue` 通过 `:deep()` 穿透 Element Plus，统一将顶部两只基金代码输入框与底部 AI 聊天输入框改为深色半透明背景、弱化深色内边线、浅灰占位符与高对比浅色正文，并保留主题蓝 focus 发光高亮，已消除深色工作台中的刺眼白色输入块。
