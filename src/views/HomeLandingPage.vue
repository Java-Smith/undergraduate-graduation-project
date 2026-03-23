<template>
  <el-container class="home-page">
    <el-main class="home-main">
      <!-- 顶部 Hero 区 -->
      <section class="hero-section">
        <div class="hero-left">
          <div class="hero-label-row">
            <span class="hero-pill">智能基金分析 · Demo</span>
            <span class="hero-tag">实时大盘 &amp; 深度诊断</span>
          </div>
          <h1 class="hero-title">
            把
            <span class="hero-highlight">基金分析</span>
            变成一块<br />
            兼顾
            <span class="hero-highlight">效率</span>
            与
            <span class="hero-highlight">风控</span>
            的仪表盘
          </h1>
          <p class="hero-subtitle">
            一屏聚合市场温度、行业主线与单只基金体检。适合投研同学快速扫盘，亦适合普通投资者获得结构化、可追问的 AI 诊断视角。
          </p>

          <div class="hero-actions">
            <el-button
              type="primary"
              size="large"
              class="hero-btn primary"
              @click="goToMarket"
            >
              进入市场大盘看板
            </el-button>
            <el-button
              type="success"
              size="large"
              class="hero-btn"
              @click="goToFund"
            >
              体验基金 AI 分析
            </el-button>
          </div>

          <div class="hero-meta">
            <span>前端 Mock 示例 · 不构成任何投资建议</span>
          </div>
        </div>

        <div class="hero-right">
          <el-card class="hero-card" shadow="hover">
            <div class="hero-card-header">
              <span class="hero-card-title">今日概览（示意）</span>
              <span class="hero-card-subtitle">市场情绪 &amp; 基金扫描</span>
            </div>
            <div class="hero-card-body">
              <div class="hero-metrics">
                <div class="hero-metric">
                  <div class="metric-label">市场温度</div>
                  <div class="metric-value heat">偏热 · 72</div>
                  <div class="metric-desc">上涨家数略多于下跌，短线情绪偏进取。</div>
                </div>
                <div class="hero-metric">
                  <div class="metric-label">主线板块</div>
                  <div class="metric-value">半导体 &amp; 创新药</div>
                  <div class="metric-desc">科技与医药获得资金净流入，成长风格占优。</div>
                </div>
                <div class="hero-metric">
                  <div class="metric-label">基金体检</div>
                  <div class="metric-value fund">支持单只基金风险收益画像</div>
                  <div class="metric-desc">结合净值曲线、回撤与夏普比率，生成结构化诊断。</div>
                </div>
              </div>
            </div>
          </el-card>
        </div>
      </section>

      <!-- 功能入口卡片 -->
      <section class="entry-section">
        <h2 class="section-title">你可以在这里做什么？</h2>
        <p class="section-subtitle">
          我们将常见的基金研究任务拆成两类视图：宏观市场快速扫盘与单只基金深度体检，你可以自由在两者之间切换。
        </p>

        <el-row :gutter="16" class="entry-row">
          <el-col :span="12">
            <el-card class="entry-card" shadow="hover" @click="goToMarket">
              <div class="entry-card-header">
                <span class="entry-pill market">大盘视角</span>
                <h3 class="entry-title">市场大盘看板</h3>
              </div>
              <p class="entry-desc">
                聚焦上证指数、沪深 300 等核心指数走势，结合涨跌家数与行业资金流向，一眼看懂今日市场是“冰点抄底”还是“情绪亢奋”。
              </p>
              <ul class="entry-list">
                <li>近 3 个月上证 &amp; 沪深 300 日线走势</li>
                <li>今日市场温度计：涨跌家数、情绪热度、风险提示</li>
                <li>行业资金净流入/流出与主线板块识别</li>
              </ul>
              <div class="entry-cta">
                <span>前往看板</span>
              </div>
            </el-card>
          </el-col>

          <el-col :span="12">
            <el-card class="entry-card" shadow="hover" @click="goToFund">
              <div class="entry-card-header">
                <span class="entry-pill fund">单基金视角</span>
                <h3 class="entry-title">基金分析助手</h3>
              </div>
              <p class="entry-desc">
                输入基金代码，快速浏览基础概况与净值曲线，并通过 AI 生成结构化诊断报告，再用追问对话补齐你的疑问。
              </p>
              <ul class="entry-list">
                <li>基金基础信息与关键绩效指标（收益、回撤、夏普等）</li>
                <li>近 6 个月净值走势可视化与交互提示</li>
                <li>AI 诊断报告 + 对话式追问交互体验</li>
              </ul>
              <div class="entry-cta">
                <span>开始分析</span>
              </div>
            </el-card>
          </el-col>
        </el-row>
      </section>

      <!-- 使用建议/免责声明 -->
      <section class="note-section">
        <el-card class="note-card" shadow="never">
          <div class="note-title-row">
            <span class="note-dot"></span>
            <span class="note-title">重要提示</span>
          </div>
          <p class="note-text">
            本项目仅为前端 Mock Demo，所有市场数据、基金信息与 AI 诊断结论均为示例生成，不构成任何真实投资建议或买卖依据。真实投前请结合个人风险承受能力、投资期限与合规披露文件谨慎决策。
          </p>
        </el-card>
      </section>
    </el-main>
  </el-container>
</template>

<script setup lang="ts">
import { useRouter } from 'vue-router';

// 使用 vue-router 实现“按钮跳转”，避免依赖 App.vue 的事件回调
const router = useRouter();

const goToMarket = () => {
  // 跳转到市场大盘看板
  router.push('/market');
};

const goToFund = () => {
  // 跳转到单只基金智能分析
  router.push('/fund');
};
</script>

<style scoped>
.home-page {
  min-height: 100vh;
  background: radial-gradient(circle at top left, #020617 0, #020617 40%, #020617 100%);
  color: #e5edff;
}

.home-main {
  padding: 24px 32px 32px;
  box-sizing: border-box;
  display: flex;
  flex-direction: column;
  gap: 32px;
}

.hero-section {
  display: flex;
  align-items: stretch;
  justify-content: space-between;
  gap: 28px;
}

.hero-left {
  flex: 1.2;
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.hero-right {
  flex: 1;
  display: flex;
  align-items: stretch;
}

.hero-label-row {
  display: flex;
  align-items: center;
  gap: 10px;
}

.hero-pill {
  padding: 4px 10px;
  border-radius: 999px;
  font-size: 11px;
  font-weight: 600;
  background: linear-gradient(135deg, #22c55e, #4ade80);
  color: #022c22;
}

.hero-tag {
  font-size: 11px;
  color: #9ca3af;
  padding: 2px 8px;
  border-radius: 999px;
  border: 1px dashed rgba(148, 163, 184, 0.7);
}

.hero-title {
  margin: 10px 0 0;
  font-size: 30px;
  line-height: 1.4;
  font-weight: 700;
  letter-spacing: 0.04em;
}

.hero-highlight {
  color: #38bdf8;
}

.hero-subtitle {
  margin: 10px 0 0;
  font-size: 13px;
  color: #9ca3af;
  line-height: 1.8;
  max-width: 560px;
}

.hero-actions {
  margin-top: 18px;
  display: flex;
  gap: 12px;
}

.hero-btn.primary {
  min-width: 190px;
}

.hero-btn {
  min-width: 160px;
}

.hero-meta {
  margin-top: 8px;
  font-size: 11px;
  color: #6b7280;
}

.hero-card {
  width: 100%;
  border-radius: 16px;
  background: radial-gradient(circle at top left, rgba(37, 99, 235, 0.22), transparent 50%),
    rgba(15, 23, 42, 0.96);
  border: 1px solid rgba(148, 163, 184, 0.35);
  box-shadow: 0 18px 40px rgba(15, 23, 42, 0.9);
}

.hero-card :deep(.el-card__body) {
  padding: 14px 16px 16px;
}

.hero-card-header {
  margin-bottom: 10px;
}

.hero-card-title {
  font-size: 13px;
  font-weight: 600;
}

.hero-card-subtitle {
  display: block;
  margin-top: 2px;
  font-size: 11px;
  color: #9ca3af;
}

.hero-metrics {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.hero-metric {
  padding: 8px 10px;
  border-radius: 10px;
  background: rgba(15, 23, 42, 0.9);
  border: 1px solid rgba(55, 65, 81, 0.85);
}

.metric-label {
  font-size: 11px;
  color: #9ca3af;
}

.metric-value {
  margin-top: 2px;
  font-size: 14px;
  font-weight: 600;
}

.metric-value.heat {
  color: #fde68a;
}

.metric-value.fund {
  color: #bfdbfe;
}

.metric-desc {
  margin-top: 4px;
  font-size: 11px;
  color: #d1d5db;
}

.entry-section {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.section-title {
  margin: 0;
  font-size: 18px;
  font-weight: 600;
}

.section-subtitle {
  margin: 4px 0 0;
  font-size: 12px;
  color: #9ca3af;
  max-width: 640px;
}

.entry-row {
  margin-top: 12px;
}

.entry-card {
  border-radius: 14px;
  cursor: pointer;
  background: radial-gradient(circle at top left, rgba(37, 99, 235, 0.15), transparent 50%),
    rgba(15, 23, 42, 0.96);
  border: 1px solid rgba(148, 163, 184, 0.3);
  transition: transform 0.15s ease, box-shadow 0.15s ease, border-color 0.15s ease;
}

.entry-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 18px 40px rgba(15, 23, 42, 0.95);
  border-color: rgba(96, 165, 250, 0.8);
}

.entry-card :deep(.el-card__body) {
  padding: 14px 16px 16px;
}

.entry-card-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 6px;
}

.entry-pill {
  font-size: 11px;
  padding: 2px 8px;
  border-radius: 999px;
}

.entry-pill.market {
  background: rgba(34, 197, 94, 0.16);
  color: #bbf7d0;
}

.entry-pill.fund {
  background: rgba(59, 130, 246, 0.18);
  color: #bfdbfe;
}

.entry-title {
  margin: 0;
  font-size: 15px;
  font-weight: 600;
}

.entry-desc {
  margin: 6px 0;
  font-size: 12px;
  color: #d1d5db;
  line-height: 1.7;
}

.entry-list {
  margin: 6px 0 0;
  padding-left: 16px;
  font-size: 12px;
  color: #9ca3af;
  line-height: 1.7;
}

.entry-cta {
  margin-top: 8px;
  font-size: 12px;
  color: #93c5fd;
}

.note-section {
  margin-top: 4px;
}

.note-card {
  border-radius: 12px;
  background: rgba(15, 23, 42, 0.98);
  border: 1px solid rgba(31, 41, 55, 0.9);
}

.note-card :deep(.el-card__body) {
  padding: 10px 12px 12px;
}

.note-title-row {
  display: flex;
  align-items: center;
  gap: 6px;
}

.note-dot {
  width: 7px;
  height: 7px;
  border-radius: 999px;
  background: #f97316;
}

.note-title {
  font-size: 12px;
  font-weight: 600;
}

.note-text {
  margin: 4px 0 0;
  font-size: 11px;
  color: #9ca3af;
  line-height: 1.7;
}
</style>

