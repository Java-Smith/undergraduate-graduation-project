## 项目概述（一句话）

基于 Vue3 + Element Plus + ECharts 构建的"智能基金分析辅助系统"前端，现已升级为前后端分离的全栈单体仓库（Monorepo），用于在"市场大盘看板 + 基金分析助手 + 自选基金库"等场景下演示市场与基金数据可视化及大模型辅助诊断流程，并逐步接入 Flask + AKShare 后端能力。

## 技术栈与核心依赖

- **前端框架与语言**
  - Vue 3（Composition API，`<script setup>`）
  - TypeScript
  - Vite（开发与打包工具）
- **前端 UI 与交互**
  - Element Plus（布局、表单、卡片、Descriptions、Scrollbar 等）
- **数据可视化**
  - ECharts（基金净值历史折线图 + 面积渐变）
- **后端框架与数据源**
  - Flask
  - Flask-CORS
  - AKShare
  - pandas
  - python-dotenv
- **其他**
  - 项目规则：`.cursor/rules/frontend-rules.mdc`（前端）与 `.cursor/rules/backend-rules.mdc`（后端），统一约束编码与回答规范。

## 核心目录结构

- `index.html`：应用入口 HTML，挂载 `#app` 容器。
- `package.json`：项目依赖与 npm 脚本配置。
- `vite.config.ts`：Vite 配置（Vue 插件、开发服务器配置）。
- `tsconfig.json`：TypeScript 编译配置。
- `src/`
  - `main.ts`：创建 Vue 应用，注册 Element Plus，全局样式，挂载根组件。
  - `router/`
    - `index.ts`：Vue Router 路由配置，提供 URL 级别导航支持。
  - `App.vue`：应用根组件，提供统一顶部导航，并通过 `<router-view />` 渲染页面。
  - `style.css`：全局基础样式（字体、背景、布局 Reset）。
  - `views/`
    - `HomeLandingPage.vue`：首页概览。
    - `MarketOverviewPage.vue`：市场大盘看板首页。
    - `FundAnalysisPage.vue`：基金分析助手视图。
    - `FundPkRoomPage.vue`：基金双向 PK 室视图。
    - `Watchlist.vue`：自选基金库视图。
  - `api/`
    - `watchlist.ts`：自选基金 API 抽象层（当前为 Mock）。
    - `mockUser.ts`：虚拟用户（Mock User）用于隔离不同用户数据。
- `backend/`
  - `venv/`：Python 虚拟环境目录（本地开发依赖隔离）。
  - `app.py`：Flask 应用主入口（初始化 CORS 与健康检查路由）。
  - `requirements.txt`：后端依赖清单。
  - `api/`：路由层目录（仅处理请求参数与响应封装）。
  - `services/`：业务逻辑层目录（基金数据查询、AKShare/模型调用编排）。
  - `utils/`
    - `response.py`：统一 JSON 响应封装。
- `.cursor/`
  - `rules/frontend-rules.mdc`：前端规则文件（限定 `src/**/*`、`*.ts`、`*.json`、`*.html`、`*.vue`）。
  - `rules/backend-rules.mdc`：后端规则文件（限定 `backend/**/*.py`，约束 Flask 分层与统一响应）。

## 当前开发状态

- **已完成**
  - 基于 Element Plus 的整体布局（Header + 左右分栏 + 卡片化设计）。
  - 顶部基金搜索与"获取数据""AI 深度诊断"按钮交互逻辑（含按钮状态控制与 loading 效果）。
  - 前端 Mock 基金基础数据与净值折线图展示。
  - 市场大盘看板页面与基金双向 PK 页面搭建。
  - 自选基金模块（API Mock + 页面 + 分析页联动 + 路由状态联动）。
  - 项目级前端规则沉淀与工程化 DRY 组件抽离（如 `FundTrendChart.vue`）。
  - 项目升级为全栈单体仓库，完成后端 `backend` 目录与 Python 虚拟环境的初始化。
  - 完成 Cursor 规则拆分：`.cursor/rules/frontend-rules.mdc`（前端）与 `.cursor/rules/backend-rules.mdc`（后端）。
  - 完成 Flask 后端基础结构初始化：`backend/app.py`、`backend/utils/response.py`、`backend/requirements.txt`。

- **进行中（规划方向）**
  - 正在初始化 Flask 后端基座，搭建路由结构与 AKShare 数据获取逻辑。
  - 前端与真实后端/大模型服务 API 对接（基金实时数据 + LLM 智能诊断 + 市场/指数/行业真实数据）。
  - 组件拆分与复用（继续把非图表类重复逻辑抽离，如 Header/DataPanel/AIPanel 等，进一步践行 DRY）。
  - 响应式与适配优化（适配不同分辨率、窄屏/移动端浏览体验）。

- **待办事项**
  - 接入真实接口后的错误处理与异常提示（含网络错误、数据格式异常、安全兜底等）。
  - 增加单元测试与基础端到端测试（保证主要交互流程稳定性）。
  - 增加主题/皮肤配置（如亮色/暗色切换、金融科技主题色可配置）。
  - 完善文档（README、API 对接约定、组件说明等）。
  - 为基金双向 PK 室扩展更多分析维度（如时间区间切换、雷达图等）。

## 已知问题与特殊规范

- **当前主要前端功能仍基于 Mock 数据**
  - 基金基础信息与净值曲线当前主要用于交互与 UI 演示，不代表真实市场。
  - AI 诊断报告与对话回复当前仍以模拟流程为主。
- **安全与防护注意事项（提前约定）**
  - 未来接入真实 API 与大模型时，严禁在前端日志或 UI 中泄露敏感信息（如密钥、令牌、隐私数据、完整内部错误栈）。
  - 对所有用户输入做必要校验与转义，避免潜在 XSS 或注入风险。
  - 对外部数据（接口返回、模型输出）进行显示层过滤与长度限制。
- **编码与协作规范**
  - 遵循 `.cursor/rules/frontend-rules.mdc` 与 `.cursor/rules/backend-rules.mdc` 中的核心原则。
  - 命名需具备业务语义，逻辑分支优先采用提前返回，避免深层嵌套。
  - 对可能失败的外部调用必须显式处理错误，禁止静默失败。
