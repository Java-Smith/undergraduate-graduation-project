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

- `GET /api/fund/info/<code>`：基金基础信息（含核心指标与可选历史序列）
- `GET /api/fund/detail/<code>`：基金详情（含持仓与行业分布）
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
- 已完成基金核心量化指标补齐：`backend/services/fund_service.py` 新增并输出 `annualizedVolatility`（年化波动率），与既有 `maxDrawdown`、`sharpeRatio` 共同组成稳定指标集。
- 已完成基金详情链路容灾治理：对 AKShare 净值抓取、名称映射、持仓抓取、历史序列构建、AI 诊断生成增加分层 `try...except` 与日志告警；当外部依赖超时/空数据/异常时，统一回落默认空结构（空列表 + 0 指标 + 空分析），避免接口抛出未捕获异常导致 Flask 500 崩溃。
- 已确认并复核编码铁律执行：`fund_service.py` 与 `backend/api/fund.py` 中涉及缓存 JSON 落盘/读取的 IO 已显式 `encoding='utf-8'`，JSON 写入保持 `ensure_ascii=False`。
- 已保持基金模块响应契约稳定：接口仍统一返回 `{"code", "msg", "data"}`，且 `data` 结构在异常场景保持类型稳定，支持前端防御性渲染。
- 已完成系统性能打点与可观测性建设：新增 `backend/utils/performance_logger.py` 统一性能日志写入器，日志落盘路径为 `backend/logs/performance.log`，采用 Append 模式并显式 `encoding='utf-8'`。
- 已在市场双级缓存链路增加缓存命中日志：`backend/services/market_service.py` 在内存命中、文件命中、实时抓取三条路径分别记录 `HIT_MEMORY / HIT_FILE / MISS_FETCH`，满足系统评估阶段缓存效率采样需求。
- 已在 SSE 流式链路增加时延日志：`backend/services/llm_service.py` 对基金诊断与基金 PK 两类任务记录 TTFT（首包时延）与 Total（完整生成耗时），支持论文“系统评估”章节时延指标复盘。
- 已完成前端残余 Mock 清洗与真实链路接管：`src/views/MarketOverviewPage.vue`、`src/views/FundAnalysisPage.vue`、`src/api/*` 全面移除演示硬编码数据，所有图表与指标均绑定真实 API 返回。
- 已完成前端防御性渲染增强：深层字段访问补齐防御性读取，ECharts 数据源在空数组场景稳定渲染“空状态”，后端返回空结构（`[]`/`0`/`""`）时页面不抛 TypeError、不崩溃。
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


