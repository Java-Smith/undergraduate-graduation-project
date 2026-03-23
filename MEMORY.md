## 项目概述（一句话）

基于 Vue3 + Element Plus + ECharts 构建的"智能基金分析辅助系统"前端，用于在"市场大盘看板 + 基金分析助手 + 自选基金库"等场景下演示市场与基金数据可视化及大模型辅助诊断流程（并为 Flask 后端对接预留 API 抽象层）。

## 技术栈与核心依赖

- **框架与语言**
  - Vue 3（Composition API，`<script setup>`）
  - TypeScript
  - Vite（开发与打包工具）
- **UI 与交互**
  - Element Plus（布局、表单、卡片、Descriptions、Scrollbar 等）
- **数据可视化**
  - ECharts（基金净值历史折线图 + 面积渐变）
- **其他**
  - 项目规则：`.cursor/rules/project-rules.mdc`（统一编码和回答规范）

## 核心目录结构

- `index.html`：应用入口 HTML，挂载 `#app` 容器。
- `package.json`：项目依赖与 npm 脚本配置。
- `vite.config.ts`：Vite 配置（Vue 插件、开发服务器配置）。
- `tsconfig.json`：TypeScript 编译配置。
- `src/`
  - `main.ts`：创建 Vue 应用，注册 Element Plus，全局样式，挂载根组件。
  - `router/`：
    - `index.ts`：Vue Router 路由配置，提供 URL 级别导航支持。
  - `App.vue`：应用根组件，提供统一顶部导航，并通过 `<router-view />` 渲染页面；支持在"首页概览""市场大盘看板""基金分析助手""基金双向 PK 室""我的自选"五个入口间切换（顶部导航仍使用原生 `<nav>` + `<button>` 实现）。
  - `style.css`：全局基础样式（字体、背景、布局 Reset）。
  - `views/`
    - `HomeLandingPage.vue`：首页概览，Hero 区 + 功能入口卡片 + 免责声明，通过 `emit('navigate')` 跳转到其他视图。
    - `MarketOverviewPage.vue`：市场大盘看板首页，包含：
      - 核心指数走势（上证指数 + 沪深 300 近 3 个月日线折线图，ECharts 实现）。
      - 今日市场温度计（涨跌家数统计、情绪热度评分、情绪文字解读）。
      - 行业资金流向列表（净流入/流出金额、流向强度标签）。
      - 市场快照（主导指数、情绪分位、风格偏好、短线风险提示）。
    - `FundAnalysisPage.vue`：基金分析助手视图，包含：
      - 顶部 Header（系统名称与副标题）。
      - 顶部搜索控制台（基金代码输入 + 获取数据 + AI 深度诊断按钮）。
      - 左侧数据面板：基金基础概况卡片（Descriptions）+ 净值 ECharts 折线图卡片。
      - 右侧 AI 面板：AI 诊断报告（滚动富文本）+ 对话气泡聊天区（用户/AI）。
    - `FundPkRoomPage.vue`：基金双向 PK 室视图，允许同时输入两只基金代码，左右分屏对比最大回撤、夏普比率和近 6 个月净值曲线，并提供 AI 生成的两只基金优劣势对比总结（当前为前端 Mock）。
    - `Watchlist.vue`：自选基金库视图，使用 `el-table` 展示收藏列表，并支持删除/取消收藏。
  - `api/`
    - `watchlist.ts`：自选基金 API 抽象层（当前为 localStorage + 500ms 延迟 Mock，可无缝替换为 Flask + axios）。
    - `mockUser.ts`：虚拟用户（Mock User）用于隔离不同用户的自选数据存储键。
- `.cursor/`
  - `rules/project-rules.mdc`：本项目的持久化规则与代码风格约定（DRY、高级工程师、命名与错误处理规范等）。

## 当前开发状态

- **已完成**
  - 基于 Element Plus 的整体布局（Header + 左右分栏 + 卡片化设计）。
  - 顶部基金搜索与"获取数据""AI 深度诊断"按钮交互逻辑（含按钮状态控制与 loading 效果）。
  - 前端 Mock 基金基础数据（名称、净值、日涨幅、近一年收益率、夏普比率、最大回撤）。
  - 近 6 个月基金单位净值的 ECharts 平滑折线图（带金融科技蓝渐变面积与 Tooltip）。
  - 右侧 AI 诊断报告区域（滚动展示 HTML/Markdown 风格的虚构分析报告）。
  - 右侧聊天追问区域（用户/AI 对话气泡 UI，基础 Mock 回复逻辑）。
  - 市场大盘看板首页 `MarketOverviewPage`：
    - 核心指数走势（上证指数 + 沪深 300 近 3 个月日线 Mock 走势）。
    - 今日市场温度计（涨跌家数、情绪热度评分与文字解读）。
    - 行业资金流向模块（净流入/流出列表 + 强度标签）。
    - 市场快照模块（主导指数、情绪分位、风格偏好、短线风险提示）。
  - 应用壳组件 `App.vue` 完成改造：提供统一顶部导航与视图切换，在"首页概览""市场大盘看板""基金分析助手""基金双向 PK 室"之间无刷新切换。
  - **导航栏优化**：顶部导航使用原生 `<nav>` + `<button>` 实现（始终平铺），并通过 Vue Router 的 `<router-view />` 渲染页面。
  - 新增基金双向 PK 室 `FundPkRoomPage.vue`：支持双基金代码输入，左右分屏对比其最大回撤、夏普比率和净值曲线，并通过抽象的大模型调用接口生成客观的优劣势对比总结（当前为前端 Mock，实现了未来接入真实 LLM 的调用骨架）。
  - 新增自选基金库 API 模拟层 `src/api/watchlist.ts`：使用 localStorage 模拟增删改查，并提供 `getWatchlist / addTOWatchlist / removeFromWatchlist` 三个异步函数（500ms 延迟）。
  - 新增自选基金页面 `src/views/Watchlist.vue`：onMounted 拉取自选列表，使用 `el-table` 展示基金代码/名称/添加时间，并支持删除/取消收藏后刷新列表。
  - 在 `FundAnalysisPage.vue` 的基金代码/名称旁新增 `⭐ 加入自选` 按钮：点击调用 `addTOWatchlist` 并同步刷新收藏状态。
  - 引入 `vue-router` 路由配置 `src/router/index.ts`，支持页面级导航（顶部导航在原有四入口基础上新增“我的自选”（`/watchlist`））。
  - 虚拟用户 `src/api/mockUser.ts`：将自选存储键与用户隔离，避免未来多用户接入时的数据串扰。
  - 引入 Pinia 自选状态缓存 `src/stores/watchlistStore.ts`：Watchlist 与智能分析页共享同一份自选列表并自动联动。
  - 交互闭环：点击 `Watchlist` 表格中的某只基金 -> 跳转 `/analysis?code=xxxx`，`FundAnalysisPage` 监听 query 自动触发搜素并渲染。
  - 体验升级：智能分析页搜索框自动防抖获取 + 500ms 加载骨架屏（深色化避免“太白”）；PK 室“获取数据”按钮防抖触发 + 骨架屏；智能分析页自选按钮支持“加入/取消”切换。
  - 体验升级：全局 Skeleton（Element Plus）深色化，修复暗色背景下骨架屏/表格加载条过白问题。
  - 体验升级：完善 Watchlist 表格暗色单元格/加载遮罩兜底，并避免暗色下出现白底。
  - 体验升级：给 `FundTrendChart` 的 ECharts 画布显式设置透明背景，避免没数据时白底盖在暗色卡片上。
  - 体验升级：修复暗色卡片下 `el-descriptions` bordered 单元格白底突兀（基金分析页/PK 室）。
  - 工程化 DRY：新增通用趋势图组件 `src/components/FundTrendChart.vue`，复用 FundAnalysis 与 FundPkRoomPage 的折线图 ECharts 逻辑。
  - 项目级规则文件 `.cursor/rules/project-rules.mdc`，约束代码风格与回答格式。

- **进行中（规划方向）**
  - 与真实后端/大模型服务的 API 对接（基金实时数据 + LLM 智能诊断 + 市场/指数/行业真实数据）。
  - 组件拆分与复用（继续把非图表类重复逻辑抽离，如 Header/DataPanel/AIPanel 等，进一步践行 DRY）。
  - 响应式与适配优化（适配不同分辨率、窄屏/移动端浏览体验）。
  - 路由增强与状态联动（例如：加入 URL 参数、对自选/分析页的刷新与状态保持进行进一步优化）。

- **待办事项**
  - 接入真实接口后的错误处理与异常提示（含网络错误、数据格式异常、安全兜底等）。
  - 增加单元测试与基础端到端测试（保证主要交互流程的稳定性）。
  - 增加主题/皮肤配置（如亮色/暗色切换、金融科技主题色可配置）。
  - 完善文档（README、API 对接约定、组件说明等）。
  - 针对 ECharts 图表增加更多交互（区间选择、数据缩放、指标对比等）。
  - 为基金双向 PK 室扩展更多分析维度（如时间区间切换、雷达图等），并与真实大模型 API 打通对比总结能力。

## 已知问题与特殊规范

- **当前均为前端 Mock 数据与逻辑**
  - 基金基础信息与净值曲线均由前端随机/静态生成，仅用于交互与 UI 演示，不代表真实市场情况。
  - AI 诊断报告与对话回复为前端写死/模拟内容，不涉及真实大模型调用。
- **安全与防护注意事项（提前约定）**
  - 未来接入真实 API 与大模型时：
    - 严禁在前端日志或 UI 中泄露敏感信息（如用户标识、密钥、内部错误栈等）。
    - 对所有用户输入做必要的校验与转义，避免潜在 XSS 或恶意 payload 注入到 DOM 或请求中。
    - 对外部数据（接口返回、模型输出）进行合理的显示层过滤和长度限制。
- **编码与协作规范**
  - 遵循 `.cursor/rules/project-rules.mdc` 中的核心原则：
    - 使用具备业务含义的命名（变量、函数、组件）。
    - 逻辑分支优先采用提前返回，避免深层嵌套。
    - 对可能失败的异步操作/外部调用必须显式处理错误（日志、提示或上抛封装错误），禁止静默失败。
    - 在协作或提交实现时，提供完整、可运行的代码片段，不使用"省略号"式占位符。
