# MEMORY

## 项目概述

智能基金分析系统已完成架构升级，当前为**前后端分离 Monorepo**：

- 前端：`src/`（Vue3 + TypeScript + Element Plus + ECharts）
- 后端：`backend/`（Flask + AKShare + LLM 服务）
- 统一仓库协同开发与联调，接口与页面按模块持续收敛为真实数据链路。

---

## 核心架构与状态

### 1) 架构形态

- 已从前端主导 + 局部 Mock 的阶段，升级为**前后端分离、服务化路由 + 业务分层**的稳定形态。
- 后端严格分层：
  - `backend/api/`：路由层（参数接收、响应封装）
  - `backend/services/`：业务层（数据抓取、聚合、缓存、容灾）
  - `backend/utils/`：统一响应与异常封装

### 2) 市场模块缓存现状（重点）

市场大盘模块已全面启用并稳定运行**长短双级缓存（内存 + 文件）**：

- 短缓存（内存）：默认 60 秒
- 长缓存（文件）：默认 5 分钟
- 温度计 AI 总结独立长缓存：
  - 内存 15 分钟
  - 文件 30 分钟

当前缓存机制状态：

- 命中优先级：内存 > 文件 > 实时抓取 > 兜底数据
- 读写与回填链路完整，已通过重启/冷启动场景验证
- 预热机制已接入，应用启动后可后台静默预热核心市场数据
- 运行稳定，无结构性中断问题

---

## API 契约更新（核心清单）

统一前缀：`/api`
统一响应结构：`{"code": 200/400/500, "msg": "...", "data": ...}`

### A. Market 模块（`/api/market/*`）

- `GET /api/market/overview`：市场概览（上证、深成指、创业板、沪深300）
- `GET /api/market/trend`：指数趋势（近 60 交易日）
- `GET /api/market/temperature`：市场温度计
  - 已新增字段：
    - `summary`（AI 盘面复盘摘要）
    - `summaryGeneratedAt`（摘要生成时间）
- `GET /api/market/sector-flows`：行业资金流（净流入/净流出 Top 组合）
- `GET /api/market/hot-concepts`：热门题材风口
- `GET /api/market/analysis`：AI 市场快照分析

### B. Fund 模块（`/api/fund/*`）

- `GET /api/fund/info/<code>`：基金基础信息（含核心指标、指标窗口 `metricWindow` 与可选历史序列）
- `GET /api/fund/detail/<code>`：基金详情（含持仓、行业分布与指标窗口）
- `POST /api/fund/chat`：基金多轮对话（SSE 流式）
- `POST /api/fund/compare-chat`：基金 PK 裁判对话（SSE 流式）

### C. 其他稳定接口

- `GET /api/health`：服务健康检查
- `GET /api/watchlist` / `POST /api/watchlist` / `DELETE /api/watchlist/<code>`：自选基金持久化

---

## 最高开发铁律（必须长期执行）

**鉴于历史教训，后端所有 Python IO 操作、日志写入、缓存存取，必须、绝对显式声明 `encoding='utf-8'`，绝不允许使用系统默认编码。**

执行要求：

- 文件读取：`open(path, 'r', encoding='utf-8')`
- 文件写入：`open(path, 'w', encoding='utf-8')`
- JSON 落盘：保持 `ensure_ascii=False`，确保中文可读
- 新增任意本地缓存/日志落地逻辑时，编码声明视为必检项

---

## 异常处理备忘录

- 当缓存被清空且恰逢 A 股休市/凌晨维护期时，AKShare 首次裸抓数据可能因超时或断连触发 500 报错，此为外部依赖正常现象，前端容灾兜底逻辑已验证可完美接管，不影响页面渲染。
- 2026-05-04 已完成 AI 分析卡顿治理：基金详情接口不再同步生成非流式 AI 诊断，AI 深度诊断统一走 `/api/fund/chat` SSE 链路；市场 AI 快照避免递归触发温度计 AI 摘要，减少冷缓存场景下的双 LLM 串行阻塞。根据用户要求，基金/PK SSE 链路必须坚持真实 LLM 输出，不再生成本地指标伪 AI 报告；真实 LLM 超时或代理异常时返回明确失败提示，避免误导。当前策略为真实输出优先：SSE 等待窗口 60 秒、JSON 摘要等待窗口 30 秒、SDK 自动重试关闭。已通过 `test_llm.py` 确认 VectorEngine 返回 429 `当前分组上游负载已饱和` 时，前端应展示模型上游饱和的真实失败原因，而不是笼统网络异常。已新增 `LLM_PROVIDER` 与 `LLM_MODEL` 配置项，当前 `backend/.env` 设置为 `LLM_PROVIDER=vectorengine`、`LLM_MODEL=deepseekv4-fast`，后续可通过修改 `.env` 快速切换 `thinkpadgemini`、GPT 等兼容服务商/模型。已增强基金诊断与基金 PK Prompt 的 Markdown 格式约束，要求 GPT 类模型在指标对比、风险指标、观察重点等二维信息场景必须输出标准 Markdown 表格，禁止使用空格模拟表格。

---

## 当前真实健康结论（2026-04-14 审计后）

- `backend/api/market.py` 导入契约与 `backend/services/market_service.py` 实现保持一致。
- `market_service.py` 暴露函数完整：
  - `get_market_overview`
  - `get_index_trend`
  - `get_market_temperature`
  - `get_sector_flows`
  - `get_hot_concepts`
  - `get_market_analysis`
- 底层关键抓取函数存在且可用（含 `_fetch_flows`）。
- 文件头编码声明存在：`# -*- coding: utf-8 -*-`。
- 缓存读写 IO 显式 UTF-8 编码已落实。
- 关键依赖 `import akshare as ak` 已存在，未发现导入缺失导致的直接结构性故障。

---

## 已完成（2026-05-10）

- 已修复基金近一年/近6月收益率严重畸变问题：`backend/services/fund_service.py` 将 `cacheSchemaVersion` 升级为 6，强制失效旧基金详情文件缓存；收益率计算口径从累计收益率百分比序列差值改为基于累计净值绝对数值列按 `(期末累计净值 / 期初累计净值 - 1)` 计算；近一年与近6月窗口过滤均先按日期升序排序后再取最新交易日回溯窗口，避免倒序数据导致 `iloc[0]`/`iloc[-1]` 取错端点；已按要求在近一年计算处加入 `【Debug-计算溯源】` 强提醒日志，输出期初/期末日期净值与最终收益率，便于核对 000001 等基金口径。

- 已完成基金量化指标 Cumprod 复权口径重构：`backend/services/fund_service.py` 将 `cacheSchemaVersion` 升级为 7，强制失效旧基金详情文件缓存；核心收益率、最大回撤、年化波动率、夏普比率均改为基于单位净值走势中的 `日增长率/净值涨跌幅` 转换得到的小数日收益率 `daily_return` 计算；近一年与近6个月窗口先按日期升序截取，再使用 `(1 + daily_return).cumprod()` 构建虚拟复权净值，收益率取 `proxy_adj_nav.iloc[-1] - 1`，最大回撤取虚拟复权净值相对滚动高点回撤，彻底避免老基金累计净值分母膨胀导致的收益率稀释。`metricWindow/chartWindow` 的 `source/riskSource` 已统一更新为 `daily_return_cumprod`。

- 已完成 Cumprod 复权口径的前端说明与 AI Prompt 同步：`src/views/FundAnalysisPage.vue` 将黄色指标说明升级为“指标口径与透明度声明”，明确核心风险指标基于公开日收益率序列，采用复利累乘（Cumprod）算法拟合复权净值测算，并说明与商业平台因无风险利率动态取值、非交易日平滑处理可能存在 ±0.2% 以内尾差；前端 `metricWindow` 默认口径同步更新为 `daily_return_cumprod`。`backend/services/llm_service.py` 已在单基金诊断、多轮追问与基金 PK 裁判 Prompt 中加入量化指标已通过日收益率复利拟合算法校准的提示，增强模型对风险指标的信任，同时保留不得给出保证收益或绝对化买卖结论的合规约束。

## 后续执行重点（简版）

1. 保持市场与基金核心接口字段稳定，禁止无通知破坏前端绑定。
2. 强化边界输入校验与可观测日志（不输出敏感信息）。
3. 逐步补齐后端测试（服务层单测 + API 集成测试）。

---

## 已完成（2026-04-14）

- 已完成市场温度计「AI 今日总结」双端升级：
  - 后端 `backend/services/market_service.py` 已提升温度摘要 LLM Prompt 约束，要求输出 3-4 句、80-120 字、明确主线板块并包含风险/仓位提示，提升复盘饱满度与专业度；
  - 前端 `src/views/MarketOverviewPage.vue` 已将「AI 今日总结」重构为科技感卡片（半透明主色底、左侧引导线、标题 Icon、右上角 REAL 时间戳、14px/1.8 行高文案）；
  - 已新增卡片底部紧凑「风口标签组」并绑定 `hotConcepts` 前 3 项，缺省回退到 `['算力主线','高股息防御','轮动博弈']`，用于填补底部空白并实现左右视觉平衡。
- 已完成基金核心量化指标补齐与口径统一：`backend/services/fund_service.py` 新增并输出 `annualizedVolatility`（年化波动率）；核心风险指标（年化波动率、夏普比率、最大回撤）已按毕业设计验收口径重构为**仅基于累计净值 `accumulated_nav` 序列**计算，禁止使用单位净值或累计收益率走势硬算风险指标；最大回撤公式统一为 `rolling_peak = accumulated_nav.cummax()`、`drawdown = accumulated_nav / rolling_peak - 1`、`max_drawdown = drawdown.min()`，波动率与夏普基于累计净值日收益率计算。收益率指标仍优先采用 `累计收益率走势` 的阶段差值作为平台阶段涨幅口径；若累计净值不可用，风险指标返回安全空值并记录日志，不再静默回退单位净值。`metricWindow/chartWindow` 已新增 `riskSource/riskSourceLabel`，旧基金详情文件缓存已升级为 `cacheSchemaVersion=5` 自动失效重算。
- 已完成基金近 6 个月走势图窗口修正：后端历史序列不再固定截取 60 个交易点，而是按最新交易日向前截取 6 个自然月；接口新增 `chartWindow/chartReturn/chartMaxDrawdown` 返回图表窗口收益与最大回撤，前端 `src/views/FundAnalysisPage.vue` 在图表卡片副标题展示图表窗口口径，避免将近一年核心指标与近 6 个月图表指标混用。2026-05-10 已修复累计收益率序列部分日期缺值导致 `chartReturn=NaN` 进入 JSON 响应的问题，新增 `_safe_round` 对所有数值指标做 `NaN/Infinity` 归零保护；前端基础概况卡片已新增“指标口径与使用声明”，明确风险指标基于公开累计净值序列估算、商业平台可能因复权修正/分红再投资/内部缓存存在轻微差异，且本页面不构成投资建议。
- 已完成基金详情链路容灾治理：对 AKShare 净值抓取、名称映射、持仓抓取、历史序列构建、AI 诊断生成增加分层 `try...except` 与日志告警；当外部依赖超时/空数据/异常时，统一回落默认空结构（空列表 + 0 指标 + 空分析），避免接口抛出未捕获异常导致 Flask 500 崩溃。
- 已确认并复核编码铁律执行：`fund_service.py` 与 `backend/api/fund.py` 中涉及缓存 JSON 落盘/读取的 IO 已显式 `encoding='utf-8'`，JSON 写入保持 `ensure_ascii=False`。
- 已保持基金模块响应契约稳定：接口仍统一返回 `{"code", "msg", "data"}`，且 `data` 结构在异常场景保持类型稳定，支持前端防御性渲染。
- 已完成系统性能打点与可观测性建设：新增 `backend/utils/performance_logger.py` 统一性能日志写入器，日志落盘路径为 `backend/logs/performance.log`，采用 Append 模式并显式 `encoding='utf-8'`。
- 已在市场双级缓存链路增加缓存命中日志：`backend/services/market_service.py` 在内存命中、文件命中、实时抓取三条路径分别记录 `HIT_MEMORY / HIT_FILE / MISS_FETCH`，满足系统评估阶段缓存效率采样需求。
- 已在 SSE 流式链路增加时延日志：`backend/services/llm_service.py` 对基金诊断与基金 PK 两类任务记录 TTFT（首包时延）与 Total（完整生成耗时），支持论文“系统评估”章节时延指标复盘。
- 已完成前端残余 Mock 清洗与真实链路接管：`src/views/MarketOverviewPage.vue`、`src/views/FundAnalysisPage.vue`、`src/api/*` 全面移除演示硬编码数据，所有图表与指标均绑定真实 API 返回。
- 已完成前端防御性渲染增强：深层字段访问补齐防御性读取，ECharts 数据源在空数组场景稳定渲染“空状态”，后端返回空结构（`[]`/`0`/`""`）时页面不抛 TypeError、不崩溃。
- 已完成基金分析页布局交互增强：`src/views/FundAnalysisPage.vue` 复用基金 PK 页拖拽分栏思路，在左侧基金数据区与右侧 AI 追问面板之间新增可拖拽分隔线，桌面端支持动态调整左右宽度，小屏幕下自动回退单列布局。
- 已完成基金指标口径前后端联调：`src/views/FundAnalysisPage.vue` 与 `src/views/FundPkRoomPage.vue` 已消费后端 `metricWindow` 字段，页面标签从固定“近一年”升级为动态窗口标签；指标窗口文案已明确“最新交易日”而非系统当前日期，并展示 `累计收益率/平台阶段涨幅口径`；最大回撤前端按平台习惯展示为正向幅度，AI 单基金诊断与 PK 裁判 Prompt 已注入指标计算窗口、年化波动率、窗口收益率、窗口夏普与窗口最大回撤，避免模型混淆“近一年”和“全历史”口径。
- 已完成自选页 Mock 身份清理：删除 `src/api/mockUser.ts` 并同步改造 `src/views/Watchlist.vue`，彻底收敛到后端持久化链路。
- 已更新仓库忽略策略：`.gitignore` 新增 `backend/logs/`，避免本地性能日志污染版本库。
- 已新增项目交接文档：`CURSOR_HANDOVER.md`（位于仓库根目录）。
- 交接文档已覆盖：
  - 全栈技术栈与核心依赖版本（前端/后端）
  - 核心目录结构树与关键文件职责
  - 市场大盘与基金分析的数据流转与缓存机制
  - 必须协同阅读文档（`MEMORY.md` + `THESIS_JOURNAL.md`）
- 注意：当前仓库未检索到 `THESIS_JOURNAL.md` 实体文件；交接文档中已明确提示接手方先确认该文档位置后再做架构级改动。
- 已完成 `THESIS_JOURNAL.md` 初始化与历史追溯补全：
  - 基于 Git Log + `MEMORY.md` + 现有目录结构，追加 5 条按时间线的核心里程碑日志；
  - 覆盖系统架构、数据容灾、性能优化、SSE 流式核心链路与持久化闭环；
  - 每条日志均包含阶段定位、技术难点、解决策略与验证结论，可直接用于论文素材提取。
- 已完成 AI 分析卡顿治理（2026-05-04）：
  - 后端 `backend/api/fund.py` 中 `/api/fund/info/<code>` 与 `/api/fund/detail/<code>` 改为 `include_ai_analysis=False`，避免获取基金基础数据时同步等待非流式 LLM 诊断；
  - 后端 `backend/services/llm_service.py` 移除 `generate_market_snapshot` 中的 `time.sleep(2)` 硬编码阻塞，新增 JSON LLM 调用独立超时 `_AI_JSON_TIMEOUT_SECONDS=30.0`，SSE 通用超时调整为 `_AI_TIMEOUT_SECONDS=60.0`，并设置 `max_retries=0` 避免 SDK 自动重试把等待时间成倍放大；
  - 后端 `backend/services/market_service.py` 的 `_fetch_market_analysis` 改为读取原始温度数据，不再通过 `get_market_temperature()` 递归触发温度计 AI 摘要，避免市场 AI 快照在冷缓存下出现双 LLM 串行等待；
  - 前端 `src/api/market.ts` 将普通市场接口超时提升至 15 秒，并为温度计/市场 AI 分析新增 35 秒的 AI 专用请求客户端，避免前端 8 秒超时早于后端降级策略触发；
  - 基金诊断与基金 PK SSE 链路已取消本地指标伪 AI 报告；真实 LLM 因代理、校园网或服务端异常失败时，仅返回明确失败提示，保证用户看到的分析结论必须来自真实大模型；
  - 已通过 `compile()` 对 `backend/services/llm_service.py`、`backend/services/market_service.py`、`backend/api/fund.py` 完成语法检查，通过前端 `src/api/market.ts` linter 检查。


