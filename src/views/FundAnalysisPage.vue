<template>
  <div class="fund-app-page">
    <el-main class="app-main">
      <section class="page-hero">
        <div>
          <p class="page-eyebrow">基金分析助手</p>
          <h1 class="page-title">真实数据诊断与多轮追问分析</h1>
        </div>
        <p class="page-summary">
          输入基金代码后获取基础概况、净值走势与持仓分布，再由 AI 输出诊断并支持连续追问。
        </p>
      </section>

      <!-- 顶部搜索控制台 -->
      <div class="search-bar">
        <el-input
          v-model="searchCode"
          placeholder="请输入基金代码 (如: 000001)"
          class="search-input"
          clearable
          @keyup.enter="handleFetchData"
        >
          <template #prepend>
            <span class="search-label">基金代码</span>
          </template>
        </el-input>

        <el-button
          type="primary"
          :loading="isLoading"
          class="search-btn"
          @click="handleFetchData"
        >
          获取数据
        </el-button>

        <el-button
          type="success"
          :disabled="!hasData || aiLoading"
          :loading="aiLoading"
          class="ai-btn"
          @click="handleRunAIDiagnosis"
        >
          AI 深度诊断
        </el-button>
      </div>

      <!-- 主体左右分栏 -->
      <div class="content-row-wrapper">
        <div
          class="content-grid"
          :class="{ 'is-resizing': isDragging }"
          :style="{
            gridTemplateColumns: `minmax(0, calc(${leftPanelWidth}% - 8px)) 12px minmax(360px, 1fr)`,
          }"
        >
          <!-- 左侧：基金数据与可视化面板 -->
          <section class="left-panel">
            <!-- 卡片 A：基金基础概况 -->
            <el-card class="card fund-base-card" shadow="hover">
              <template #header>
                <div class="card-header">
                  <span>基金基础概况</span>

                  <div class="fund-base-header-right" v-if="hasData">
                    <span class="card-header-tag">
                      {{ fundBaseInfo?.code }} · {{ fundBaseInfo?.name }}
                    </span>
                    <WatchlistStar
                      :fund-code="fundBaseInfo?.code || ''"
                      :fund-name="fundBaseInfo?.name || ''"
                    />
                  </div>

                  <span class="card-header-tag placeholder" v-else>
                    等待加载基金数据
                  </span>
                </div>
              </template>

              <div v-if="hasData" class="fund-base-body">
                <el-descriptions
                  :column="3"
                  border
                  size="small"
                  class="fund-descriptions"
                >
                  <el-descriptions-item label="基金名称">
                    {{ fundBaseInfo?.name }}
                  </el-descriptions-item>
                  <el-descriptions-item label="基金代码">
                    {{ fundBaseInfo?.code }}
                  </el-descriptions-item>
                  <el-descriptions-item label="当前单位净值">
                    <span class="value-strong">{{ formatDecimal(fundBaseInfo?.nav, 4) }}</span>
                  </el-descriptions-item>
                  <el-descriptions-item label="日增长率">
                    <span
                      :class="[
                        'value-tag',
                        fundBaseInfo && fundBaseInfo.dailyGrowthRate >= 0
                          ? 'positive'
                          : 'negative'
                      ]"
                    >
                      {{ formatPercent(fundBaseInfo?.dailyGrowthRate || 0) }}
                    </span>
                  </el-descriptions-item>
                  <el-descriptions-item :label="`${metricWindowLabel}收益率`">
                    <span
                      :class="[
                        'value-tag',
                        fundBaseInfo && fundBaseInfo.oneYearReturn >= 0
                          ? 'positive'
                          : 'negative'
                      ]"
                    >
                      {{ formatPercent(fundBaseInfo?.oneYearReturn || 0) }}
                    </span>
                  </el-descriptions-item>
                  <el-descriptions-item :label="`${metricWindowLabel}年化波动率`">
                    <span class="value-strong">
                      {{ formatPercent(fundBaseInfo?.annualizedVolatility || 0) }}
                    </span>
                  </el-descriptions-item>
                  <el-descriptions-item :label="`${metricWindowLabel}夏普比率`">
                    <span class="value-strong">
                      {{ formatDecimal(fundBaseInfo?.sharpeRatio, 2) }}
                    </span>
                  </el-descriptions-item>
                  <el-descriptions-item :label="`${metricWindowLabel}最大回撤`">
                    <span class="value-tag negative">
                      {{ formatDrawdownPercent(fundBaseInfo?.maxDrawdown || 0) }}
                    </span>
                  </el-descriptions-item>
                  <el-descriptions-item label="指标窗口" :span="2">
                    <span class="metric-window-text">{{ metricWindowText }}</span>
                  </el-descriptions-item>
                </el-descriptions>
                <div class="metric-disclaimer">
                  <p class="metric-disclaimer-title">指标口径与透明度声明</p>
                  <p>{{ metricDisclaimerText }}</p>
                  <p>本页面仅用于毕业设计系统展示与辅助分析，不构成任何投资建议。</p>
                </div>
              </div>
              <div v-else-if="isLoading" class="fund-base-skeleton">
                <el-skeleton :rows="6" animated />
              </div>
              <div v-else class="fund-base-placeholder">
                <p>请先在顶部输入基金代码并点击「获取数据」，系统将优先请求真实后端接口。</p>
                <p class="hint">若未查到基金，则页面会直接进入空状态，不再降级演示数据。</p>
              </div>
            </el-card>

            <!-- 卡片 B：净值走势图表 -->
            <el-card class="card nav-chart-card" shadow="hover">
              <template #header>
                <div class="card-header">
                  <span>近 6 个月单位净值走势</span>
                  <span class="card-header-sub">
                    {{ chartWindowSummary }}
                  </span>
                </div>
              </template>

              <div class="chart-wrapper">
                <FundTrendChart
                  :dates="navChartDates || []"
                  :series="navChartSeries || []"
                  :height="260"
                />
                <div v-if="isLoading" class="chart-mask">
                  <p>正在加载净值数据...</p>
                  <el-skeleton :rows="3" animated style="width: 100%" />
                </div>
                <div v-else-if="!hasData" class="chart-mask">
                  <p>未找到基金或暂无净值数据</p>
                </div>
              </div>
            </el-card>

            <!-- 卡片 C：重仓股与行业分布（左下角新增） -->
            <el-card
              class="card holding-card"
              shadow="hover"
              v-loading="isLoading"
              element-loading-background="rgba(0, 0, 0, 0.8)"
              element-loading-text="正在获取持仓明细..."
            >
              <template #header>
                <div class="card-header holding-card-header">
                  <div class="holding-card-title-row">
                    <span>基金持仓与行业分布</span>
                    <el-tag
                      v-if="fundHoldingQuarterLabel"
                      size="small"
                      effect="plain"
                      class="quarter-tag"
                    >
                      {{ fundHoldingQuarterLabel }}
                    </el-tag>
                  </div>
                  <span class="card-header-sub">最新披露持仓结构</span>
                </div>
              </template>

              <div class="holding-grid">
                <div class="position-panel">
                  <div class="panel-head">
                    <p class="panel-title">重仓股明细（Top 10）</p>
                    <span class="panel-meta">固定高度 · 支持滚动</span>
                  </div>
                  <div v-if="fundPositions.length > 0" class="position-list-shell">
                    <div class="position-list">
                      <div
                        v-for="(item, index) in fundPositions"
                        :key="`${item.stockCode ?? item.stockName}-${index}`"
                        class="position-item"
                      >
                        <span class="position-rank">{{ index + 1 }}</span>
                        <div class="position-meta">
                          <span class="position-name">{{ item.stockName }}</span>
                          <span v-if="item.stockCode" class="position-code">{{ item.stockCode }}</span>
                        </div>
                        <span class="position-ratio">{{ formatDecimal(item.positionRatio, 2) }}%</span>
                      </div>
                    </div>
                  </div>
                  <div v-else class="holding-empty">
                    {{ fundHoldingMessage }}
                  </div>
                </div>

                <div class="industry-panel">
                  <div class="panel-head">
                    <p class="panel-title">行业分布</p>
                    <span class="panel-meta">按重仓股聚合</span>
                  </div>
                  <div class="industry-chart-shell">
                    <IndustryDonutChart
                      :data="fundHolding?.industryDistribution || []"
                      :height="210"
                      :empty-text="fundHoldingMessage || '暂无数据'"
                    />
                  </div>
                </div>
              </div>
            </el-card>
          </section>

          <div
            class="resize-handle"
            :class="{ 'is-dragging': isDragging }"
            role="separator"
            aria-label="拖拽调整基金数据区与 AI 面板宽度"
            @mousedown.prevent="startDrag"
          ></div>

          <!-- 右侧：AI 智能交互面板 -->
          <section class="right-panel">
            <el-card class="card ai-card" shadow="hover">
              <template #header>
                <div class="card-header">
                  <span>AI 智能分析与追问</span>
                  <span class="card-header-sub">
                    {{ chatMessages.length > 0 ? '支持连续追问' : '先获取数据，再运行 AI 诊断' }}
                  </span>
                </div>
              </template>

              <div class="ai-panel">
                <div ref="chatStreamRef" class="chat-stream">
                  <div
                    v-for="msg in chatMessages"
                    :key="msg.id"
                    class="chat-message-row"
                    :class="[msg.role, { 'is-diagnosis': msg.role === 'ai' && msg.id === chatMessages[0]?.id }]"
                  >
                    <div class="avatar" v-if="msg.role === 'ai'">
                      <span>AI</span>
                    </div>
                    <div
                      class="message-bubble"
                      :class="{ pending: msg.pending, streaming: msg.streaming }"
                    >
                      <div
                        v-if="msg.role === 'ai' && msg.id === chatMessages[0]?.id"
                        class="message-title"
                      >
                        AI 诊断摘要
                      </div>
                      <div
                        class="message-content"
                        v-html="getMessageHtml(msg)"
                      />
                    </div>
                    <div class="avatar user" v-if="msg.role === 'user'">
                      <span>我</span>
                    </div>
                  </div>
                  <div v-if="chatMessages.length === 0" class="chat-empty">
                    请点击上方按钮进行AI诊断。
                  </div>
                </div>

                <div class="chat-input-row">
                  <el-input
                    v-model="chatInput"
                    type="textarea"
                    :autosize="{ minRows: 1, maxRows: 3 }"
                    :placeholder="chatPlaceholder"
                    class="chat-input"
                    :disabled="!hasData"
                    @keydown.enter.exact.prevent="handleSendMessage"
                  />
                  <el-button
                    type="primary"
                    class="chat-send-btn"
                    :loading="isChatSubmitting"
                    :disabled="!hasData || !chatInput.trim() || isChatSubmitting"
                    @click="handleSendMessage"
                  >
                    发送
                  </el-button>
                </div>
                <div v-if="!hasData" class="chat-disabled-tip">
                  为保证上下文一致，请先完成基金数据获取，再开始与 AI 进行追问对话。
                </div>
              </div>
            </el-card>
          </section>
        </div>
      </div>
    </el-main>
  </div>
</template>

<script setup lang="ts">
import {
  ref,
  computed,
  onMounted,
  onBeforeUnmount
} from 'vue';
import { marked } from 'marked';
import { ElMessage } from 'element-plus';
import { useRoute } from 'vue-router';
import FundTrendChart from '../components/FundTrendChart.vue';
import IndustryDonutChart from '../components/IndustryDonutChart.vue';
import WatchlistStar from '../components/WatchlistStar.vue';
import { useSmartChat, type SmartChatMessage } from '../composables/useSmartChat';

interface MetricWindowPayload {
  type: 'one_year' | 'since_inception' | string;
  label: string;
  startDate: string;
  endDate: string;
  tradingDays: number;
  source?: string;
  sourceLabel?: string;
  riskSource?: string;
  riskSourceLabel?: string;
  isFallbackToInception: boolean;
}

interface FundBaseInfo {
  code: string;
  name: string;
  nav: number;
  dailyGrowthRate: number; // 日增长率
  oneYearReturn: number; // 指标窗口收益
  annualizedVolatility: number;
  sharpeRatio: number;
  maxDrawdown: number;
  metricWindow: MetricWindowPayload;
  chartWindow?: MetricWindowPayload;
  chartReturn?: number;
  chartMaxDrawdown?: number;
  aiAnalysis?: string;
  fundHolding?: FundHoldingPayload;
}

interface NavPoint {
  date: string;
  value: number;
}

interface FundHistoryPayload {
  dates: string[];
  values: number[];
}

interface FundHoldingPosition {
  stockCode?: string;
  stockName: string;
  positionRatio: number;
}

interface IndustryDistributionItem {
  name: string;
  value: number;
}

interface FundHoldingPayload {
  positions: FundHoldingPosition[];
  industryDistribution: IndustryDistributionItem[];
  message: string;
  quarterLabel: string;
}

const route = useRoute();

const searchCode = ref('000001');
const isLoading = ref(false);
const hasData = ref(false);

const fundBaseInfo = ref<FundBaseInfo | null>(null);
const navSeries = ref<NavPoint[]>([]);
const fundHolding = ref<FundHoldingPayload>({
  positions: [],
  industryDistribution: [],
  message: '暂无持仓公开数据',
  quarterLabel: ''
});

const chatInput = ref('');
const aiLoading = ref(false);
const leftPanelWidth = ref(62);
const isDragging = ref(false);
const { chatMessages, isStreaming: isChatSubmitting, chatStreamRef, sendMessage: sendSmartChatMessage, resetMessages: resetChatMessages } = useSmartChat();

const chatPlaceholder = computed(
  () => '请输入追问内容，例如：该基金在当前市场环境下适合继续定投吗？'
);

marked.setOptions({
  breaks: true,
  gfm: true
});

const escapeHtml = (content: string) => {
  return String(content || '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
};

const renderMarkdown = (content: string) => {
  const normalizedContent = String(content || '').trim();
  if (!normalizedContent) {
    return '';
  }
  return marked.parse(escapeHtml(normalizedContent)) as string;
};

const getPendingMessageText = (message: SmartChatMessage) => {
  if (!message.pending) {
    return message.content;
  }

  const normalizedContent = String(message.content || '').trim();
  if (normalizedContent) {
    return normalizedContent;
  }

  return 'AI 正在深度思考...';
};

const getMessageHtml = (message: SmartChatMessage) => {
  return renderMarkdown(getPendingMessageText(message));
};

const buildChatRequestPayload = (
  currentFundCode: string,
  content: string,
  excludedMessageIds: number[] = []
) => {
  const excludedSet = new Set(excludedMessageIds);
  const historyPayload = chatMessages.value
    .filter((item) => !item.pending && !excludedSet.has(item.id))
    .map((item) => ({
      role: item.role === 'ai' ? 'assistant' : 'user',
      content: item.content
    }));

  return {
    fundCode: currentFundCode,
    history: historyPayload,
    message: content
  };
};

const resetFundAnalysisState = (options?: {
  clearSearchCode?: boolean;
  clearChatMessages?: boolean;
}) => {
  const shouldClearChatMessages = options?.clearChatMessages ?? true;

  hasData.value = false;
  fundBaseInfo.value = null;
  navSeries.value = [];
  fundHolding.value = {
    positions: [],
    industryDistribution: [],
    message: '暂无持仓公开数据',
    quarterLabel: ''
  };

  if (shouldClearChatMessages) {
    resetChatMessages();
  }

  if (options?.clearSearchCode) {
    searchCode.value = '';
  }
};

// 图表数据准备：把 ECharts option 逻辑交给 FundTrendChart 组件复用
const navChartDates = computed(() => navSeries.value.map((d) => d.date));
const navChartSeries = computed(() => {
  if (navSeries.value.length === 0) {
    return [];
  }

  return [
    {
      name: '单位净值',
      color: '#3B82F6',
      values: navSeries.value.map((d) => d.value),
      areaGradient: {
        top: 'rgba(59,130,246,0.35)',
        bottom: 'rgba(59,130,246,0.02)'
      }
    }
  ];
});

const fundPositions = computed(() => fundHolding.value.positions);
const industryDistribution = computed(() => fundHolding.value.industryDistribution);
const fundHoldingQuarterLabel = computed(() => {
  return String(fundHolding.value.quarterLabel || '').trim();
});
const fundHoldingMessage = computed(() => {
  const normalizedMessage = String(fundHolding.value.message || '').trim();
  return normalizedMessage || '暂无持仓公开数据';
});
const metricWindowLabel = computed(() => {
  return String(fundBaseInfo.value?.metricWindow?.label || '近一年').trim() || '近一年';
});
const metricWindowText = computed(() => {
  const windowInfo = fundBaseInfo.value?.metricWindow;
  const sourceLabel = String(windowInfo?.sourceLabel || '日收益率复利累乘虚拟复权净值口径').trim();
  const riskSourceLabel = String(windowInfo?.riskSourceLabel || '日收益率复利累乘虚拟复权净值风险口径').trim();
  if (!windowInfo?.startDate || !windowInfo?.endDate) {
    return `${metricWindowLabel.value}核心指标口径 · 收益：${sourceLabel} · 风险：${riskSourceLabel}`;
  }

  return `${metricWindowLabel.value}核心指标口径：${windowInfo.startDate} 至 ${windowInfo.endDate}（最新交易日），共 ${windowInfo.tradingDays || 0} 个净值点 · 收益：${sourceLabel} · 风险：${riskSourceLabel}`;
});

const metricDisclaimerText = computed(() => {
  return '本系统核心风险指标（最大回撤、夏普比率等）基于公开日收益率序列，采用复利累乘（Cumprod）算法拟合复权净值测算得出。与商业平台因“无风险利率动态取值”或“非交易日平滑处理”可能存在 ±0.2% 以内的微小尾差。本系统坚持算法全链路透明与本地可复现，特此声明。';
});

const chartWindowSummary = computed(() => {
  const windowInfo = fundBaseInfo.value?.chartWindow;
  if (!hasData.value || !windowInfo?.startDate || !windowInfo?.endDate) {
    return '真实净值序列 / 空状态安全兜底';
  }

  return `${windowInfo.startDate} 至 ${windowInfo.endDate} · 收益 ${formatPercent(fundBaseInfo.value?.chartReturn || 0)} · 最大回撤 ${formatDrawdownPercent(fundBaseInfo.value?.chartMaxDrawdown || 0)}`;
});

// 工具函数：百分比格式化
const formatPercent = (v: number) =>
  `${(v * 100).toFixed(2)}%`;

const formatDrawdownPercent = (v: number) =>
  `${(Math.abs(v) * 100).toFixed(2)}%`;

const formatDecimal = (value: number | null | undefined, digits: number): string => {
  const numericValue = Number(value);
  if (!Number.isFinite(numericValue)) {
    return (0).toFixed(digits);
  }
  return numericValue.toFixed(digits);
};

const buildNavSeriesFromHistory = (
  history: FundHistoryPayload | null | undefined
): NavPoint[] => {
  if (!history || !Array.isArray(history.dates) || !Array.isArray(history.values)) {
    return [];
  }

  if (history.dates.length === 0 || history.dates.length !== history.values.length) {
    return [];
  }

  return history.dates.reduce<NavPoint[]>((series, date, index) => {
    const normalizedDate = String(date).trim();
    const normalizedValue = Number(history.values[index]);

    if (!normalizedDate || !Number.isFinite(normalizedValue)) {
      return series;
    }

    series.push({
      date: normalizedDate,
      value: normalizedValue
    });
    return series;
  }, []);
};

const normalizeMetricWindowPayload = (
  payload: Partial<MetricWindowPayload> | null | undefined
): MetricWindowPayload => {
  if (!payload || typeof payload !== 'object') {
    return {
      type: 'one_year',
      label: '近一年',
      startDate: '',
      endDate: '',
      tradingDays: 0,
      source: 'daily_return_cumprod',
      sourceLabel: '日收益率复利累乘虚拟复权净值口径',
      riskSource: 'daily_return_cumprod',
      riskSourceLabel: '日收益率复利累乘虚拟复权净值风险口径',
      isFallbackToInception: false
    };
  }

  const type = String(payload.type || 'one_year').trim() || 'one_year';
  const label = String(payload.label || (type === 'since_inception' ? '成立以来' : '近一年')).trim();
  const tradingDays = Number(payload.tradingDays ?? 0);

  return {
    type,
    label: label || '近一年',
    startDate: String(payload.startDate || '').trim(),
    endDate: String(payload.endDate || '').trim(),
    tradingDays: Number.isFinite(tradingDays) ? Math.max(0, Math.trunc(tradingDays)) : 0,
    source: String(payload.source || 'daily_return_cumprod').trim() || 'daily_return_cumprod',
    sourceLabel: String(payload.sourceLabel || '日收益率复利累乘虚拟复权净值口径').trim() || '日收益率复利累乘虚拟复权净值口径',
    riskSource: String(payload.riskSource || 'daily_return_cumprod').trim() || 'daily_return_cumprod',
    riskSourceLabel: String(payload.riskSourceLabel || '日收益率复利累乘虚拟复权净值风险口径').trim() || '日收益率复利累乘虚拟复权净值风险口径',
    isFallbackToInception: Boolean(payload.isFallbackToInception)
  };
};

const normalizeFundHoldingPayload = (
  payload: FundHoldingPayload | null | undefined
): FundHoldingPayload => {
  if (!payload || typeof payload !== 'object') {
    return {
      positions: [],
      industryDistribution: [],
      message: '暂无持仓公开数据',
      quarterLabel: ''
    };
  }

  const normalizedPositions = Array.isArray(payload.positions)
    ? payload.positions.reduce<FundHoldingPosition[]>((list, item) => {
      const stockName = String(item?.stockName ?? '').trim();
      const positionRatio = Number(item?.positionRatio);
      if (!stockName || !Number.isFinite(positionRatio)) {
        return list;
      }
      list.push({
        stockCode: item?.stockCode ? String(item.stockCode).trim() : undefined,
        stockName,
        positionRatio
      });
      return list;
    }, [])
    : [];

  const normalizedIndustryDistribution = Array.isArray(payload.industryDistribution)
    ? payload.industryDistribution.reduce<IndustryDistributionItem[]>((list, item) => {
      const name = String(item?.name ?? '').trim();
      const value = Number(item?.value);
      if (!name || !Number.isFinite(value) || value <= 0) {
        return list;
      }
      list.push({ name, value });
      return list;
    }, [])
    : [];

  const message = String(payload.message ?? '').trim();
  const quarterLabel = String(payload.quarterLabel ?? '').trim();

  if (normalizedPositions.length > 0) {
    return {
      positions: normalizedPositions,
      industryDistribution: normalizedIndustryDistribution,
      message: message || '',
      quarterLabel
    };
  }

  return {
    positions: [],
    industryDistribution: normalizedIndustryDistribution,
    message: message || '暂无持仓公开数据',
    quarterLabel
  };
};

// 顶部：获取数据（支持按钮点击/回车触发）
let fundFetchRequestId = 0;

const fetchFundData = async (rawCode: string) => {
  const code = rawCode.trim();
  if (!code) {
    ElMessage.warning('请输入基金代码');
    return;
  }

  const requestId = ++fundFetchRequestId;

  isLoading.value = true;
  resetFundAnalysisState();

  try {
    const response = await fetch(`http://127.0.0.1:5000/api/fund/detail/${code}`, {
      method: 'GET'
    });

    const result = await response.json() as {
      code: number;
      msg: string;
      data?: Partial<FundBaseInfo> & {
        history?: FundHistoryPayload | null;
        fundHolding?: FundHoldingPayload | null;
        aiAnalysis?: string;
        metricWindow?: Partial<MetricWindowPayload> | null;
        chartWindow?: Partial<MetricWindowPayload> | null;
        chartReturn?: number;
        chartMaxDrawdown?: number;
      };
    };

    if (!response.ok || result.code !== 200 || !result.data) {
      throw new Error(result.msg || `HTTP 请求失败:${response.status}`);
    }

    if (requestId !== fundFetchRequestId) return;

    const historyNavSeries = buildNavSeriesFromHistory(result.data.history);
    const normalizedHolding = normalizeFundHoldingPayload(result.data.fundHolding);

    fundBaseInfo.value = {
      code: String(result.data.code ?? code),
      name: String(result.data.name ?? `基金${code}`),
      nav: Number(result.data.nav ?? 0),
      dailyGrowthRate: Number(result.data.dailyGrowthRate ?? 0),
      oneYearReturn: Number(result.data.oneYearReturn ?? 0),
      annualizedVolatility: Number(result.data.annualizedVolatility ?? 0),
      sharpeRatio: Number(result.data.sharpeRatio ?? 0),
      maxDrawdown: Number(result.data.maxDrawdown ?? 0),
      metricWindow: normalizeMetricWindowPayload(result.data.metricWindow),
      chartWindow: normalizeMetricWindowPayload(result.data.chartWindow),
      chartReturn: Number(result.data.chartReturn ?? 0),
      chartMaxDrawdown: Number(result.data.chartMaxDrawdown ?? 0),
      aiAnalysis: String(result.data.aiAnalysis ?? '').trim(),
      fundHolding: normalizedHolding
    };
    fundHolding.value = normalizedHolding;
    navSeries.value = historyNavSeries;
    hasData.value = true;

    ElMessage.success('基金数据已加载');
  } catch (error) {
    if (requestId !== fundFetchRequestId) return;

    resetFundAnalysisState();

    const errorMessage = error instanceof Error ? error.message : '';
    const isNotFound = errorMessage.includes('404') || errorMessage.includes('未查到该基金数据');
    const isBackendUnavailable = errorMessage.includes('Failed to fetch') || errorMessage.includes('NetworkError');

    if (isNotFound) {
      ElMessage.warning('未找到基金');
    } else if (isBackendUnavailable) {
      ElMessage.error('后端服务未连接，请先启动 Flask 后端服务');
    } else {
      ElMessage.error(errorMessage || '基金数据加载失败，请稍后重试');
    }
  } finally {
    if (requestId !== fundFetchRequestId) return;
    isLoading.value = false;
  }
};

const handleFetchData = () => {
  void fetchFundData(searchCode.value);
};

const handleRunAIDiagnosis = async () => {
  if (!hasData.value || !fundBaseInfo.value || aiLoading.value) {
    return;
  }

  const currentFundCode = fundBaseInfo.value.code ?? searchCode.value.trim();
  if (!currentFundCode) {
    ElMessage.warning('当前基金代码无效，请重新获取数据。');
    return;
  }

  const diagnosisPrompt = '请基于当前基金数据，输出首次三段式深度诊断报告。';
  resetChatMessages();
  aiLoading.value = true;

  await sendSmartChatMessage({
    message: diagnosisPrompt,
    includeUserMessage: false,
    fallbackContent: 'AI 当前未返回有效内容，请稍后再试。',
    errorFallbackContent: 'AI 分析服务暂时不可用，请稍后再试。',
    createRequest: async ({ excludedMessageIds }) => fetch('http://127.0.0.1:5000/api/fund/chat', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify(buildChatRequestPayload(currentFundCode, diagnosisPrompt, excludedMessageIds))
    }),
    onFinally: () => {
      aiLoading.value = false;
    },
    onError: () => {
      ElMessage.error('AI 深度诊断失败，请稍后重试');
    }
  });
};

const handleSendMessage = async () => {
  const content = chatInput.value.trim();
  const currentFundCode = fundBaseInfo.value?.code ?? searchCode.value.trim();

  if (!content || !hasData.value || !currentFundCode || isChatSubmitting.value) {
    return;
  }

  chatInput.value = '';

  await sendSmartChatMessage({
    message: content,
    includeUserMessage: true,
    fallbackContent: 'AI 当前未返回有效内容，请稍后再试。',
    errorFallbackContent: 'AI 分析服务暂时不可用，请稍后再试。',
    createRequest: async ({ excludedMessageIds }) => fetch('http://127.0.0.1:5000/api/fund/chat', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify(buildChatRequestPayload(currentFundCode, content, excludedMessageIds))
    }),
    onError: () => {
      ElMessage.error('追问失败，请稍后重试');
    }
  });
};

const onDrag = (event: MouseEvent) => {
  const contentRow = document.querySelector(
    '.fund-app-page .content-row-wrapper'
  ) as HTMLDivElement | null;
  if (!contentRow) return;

  const rect = contentRow.getBoundingClientRect();
  if (!rect.width) return;

  const relativeX = event.clientX - rect.left;
  const nextWidth = (relativeX / rect.width) * 100;
  leftPanelWidth.value = Math.min(75, Math.max(35, nextWidth));
};

const stopDrag = () => {
  isDragging.value = false;
  window.removeEventListener('mousemove', onDrag);
  window.removeEventListener('mouseup', stopDrag);
  document.body.style.userSelect = '';
  document.body.style.cursor = '';
};

const startDrag = () => {
  isDragging.value = true;
  document.body.style.userSelect = 'none';
  document.body.style.cursor = 'col-resize';
  window.addEventListener('mousemove', onDrag);
  window.addEventListener('mouseup', stopDrag);
};

const getCodeFromRouteQuery = (): string => {
  const queryCode = route.query.code;
  if (Array.isArray(queryCode)) {
    return String(queryCode[0] ?? '').trim();
  }
  if (typeof queryCode === 'string') {
    return queryCode.trim();
  }
  return '';
};

onBeforeUnmount(() => {
  stopDrag();
});

onMounted(() => {
  const queryCode = getCodeFromRouteQuery();
  if (!queryCode) {
    return;
  }

  searchCode.value = queryCode;
  void fetchFundData(queryCode);
});
</script>

<style scoped>
.fund-app-page {
  min-height: 100%;
  background: radial-gradient(circle at top left, #0b1635 0, #050816 45%, #020617 100%);
  color: #e5edff;
}

.page-hero {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 16px;
  padding: 20px 24px;
  border: 1px solid rgba(59, 130, 246, 0.2);
  border-radius: 16px;
  background: radial-gradient(circle at top left, rgba(37, 99, 235, 0.2), transparent 48%), rgba(15, 23, 42, 0.78);
  box-shadow: 0 16px 38px rgba(0, 0, 0, 0.24);
}

.page-eyebrow {
  margin: 0 0 6px;
  font-size: 12px;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  color: #93c5fd;
}

.page-title {
  margin: 0;
  font-size: 28px;
  line-height: 1.2;
  color: #f8fbff;
}

.page-summary {
  max-width: 520px;
  margin: 0;
  font-size: 13px;
  line-height: 1.8;
  color: #9fb0d4;
}

/* 主体区域 */
.app-main {
  padding: 18px 32px 28px;
  display: flex;
  flex-direction: column;
  box-sizing: border-box;
}

/* 顶部搜索条 */
.search-bar {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  margin-bottom: 8px;
  border-radius: 12px;
  background: radial-gradient(circle at top left, rgba(37, 99, 235, 0.25), transparent 55%),
    rgba(15, 23, 42, 0.85);
  border: 1px solid rgba(148, 163, 184, 0.35);
  box-shadow: 0 18px 40px rgba(0, 0, 0, 0.35);
}

.search-input {
  max-width: 420px;
  flex: 0 0 auto;
}

.search-label {
  font-size: 13px;
  color: #9ca3af;
  padding: 0 4px;
}

.search-btn,
.ai-btn {
  min-width: 112px;
}

/* 主体左右布局 */
.content-row-wrapper {
  flex: 1;
  margin-top: 12px;
  min-height: 0;
}

.content-grid {
  height: 100%;
  min-height: 0;
  display: grid;
  grid-template-columns: minmax(0, 1.6fr) minmax(380px, 1fr);
  gap: 16px;
  align-items: stretch;
}

.content-grid.is-resizing .left-panel,
.content-grid.is-resizing .right-panel {
  border-color: rgba(56, 189, 248, 0.3) !important;
  box-shadow: 0 0 15px rgba(56, 189, 248, 0.05);
}

.content-grid.is-resizing .left-panel > *,
.content-grid.is-resizing .right-panel > * {
  opacity: 0.9;
  pointer-events: none;
}

.resize-handle {
  position: relative;
  width: 12px;
  min-height: 100%;
  cursor: col-resize;
  user-select: none;
}

.resize-handle::before {
  content: '';
  position: absolute;
  top: 0;
  bottom: 0;
  left: 50%;
  width: 1px;
  transform: translateX(-50%);
  background: rgba(148, 163, 184, 0.14);
  transition:
    background-color 0.18s ease,
    box-shadow 0.18s ease;
}

.resize-handle:hover::before,
.resize-handle.is-dragging::before {
  background: rgba(96, 165, 250, 0.6);
  box-shadow:
    0 0 0 1px rgba(96, 165, 250, 0.1),
    0 0 18px rgba(59, 130, 246, 0.28);
}

.left-panel,
.right-panel {
  min-height: 0;
  height: 100%;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.right-panel {
  position: relative;
}

/* 通用卡片样式 */
.card {
  border-radius: 14px;
  background: radial-gradient(circle at top left, rgba(37, 99, 235, 0.18), transparent 50%),
    rgba(15, 23, 42, 0.96);
  border: 1px solid rgba(148, 163, 184, 0.3);
  color: #e5edff;
  box-shadow: 0 14px 35px rgba(15, 23, 42, 0.75);
}

.card :deep(.el-card__header) {
  padding: 12px 16px;
  border-bottom: 1px solid rgba(51, 65, 85, 0.8);
  background: linear-gradient(90deg, rgba(15, 23, 42, 0.9), rgba(15, 23, 42, 0.6));
}

.card :deep(.el-card__body) {
  padding: 14px 16px 16px;
}

/* 卡片头部 */
.card-header {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 8px;
  font-size: 14px;
  font-weight: 600;
  color: #e5edff;
}

.fund-base-header-right {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-left: auto;
  min-width: 0;
}

.card-header-tag {
  font-size: 12px;
  color: #cbd5f5;
  padding: 2px 8px;
  border-radius: 999px;
  background: rgba(37, 99, 235, 0.18);
  border: 1px solid rgba(37, 99, 235, 0.4);
}

.card-header-tag.placeholder {
  background: transparent;
  border-style: dashed;
  border-color: rgba(148, 163, 184, 0.5);
  color: #9ca3af;
}

.card-header-sub {
  font-size: 11px;
  font-weight: 500;
  color: #9ca3af;
}

/* 基金基础概况 */
.fund-base-card {
  margin-bottom: 12px;
}

.fund-base-body {
  margin-top: 4px;
}

.fund-descriptions {
  --el-fill-color-blank: rgba(15, 23, 42, 0.92);
  --el-fill-color-light: rgba(15, 23, 42, 0.92);
  --el-border-color-lighter: rgba(51, 65, 85, 0.85);
  --el-text-color-primary: #e5edff;
  --el-text-color-regular: #9ca3af;
}

.fund-descriptions :deep(.el-descriptions__label) {
  font-size: 12px;
  color: #9ca3af;
}

.fund-descriptions :deep(.el-descriptions__content) {
  font-size: 13px;
  color: #e5edff;
}

/* 修复：暗色卡片下 el-descriptions bordered 单元格仍然使用浅色背景导致“白底突兀” */
.fund-descriptions :deep(.el-descriptions__body),
.fund-descriptions :deep(.el-descriptions__cell),
.fund-descriptions :deep(.el-descriptions__label),
.fund-descriptions :deep(.el-descriptions__content) {
  background-color: transparent !important;
}

.fund-descriptions :deep(.el-descriptions__cell) {
  border-color: rgba(51, 65, 85, 0.85) !important;
}

.value-strong {
  font-weight: 600;
  color: #f9fafb;
}

.value-tag {
  display: inline-flex;
  align-items: center;
  padding: 2px 8px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 500;
  border: 1px solid transparent;
}

.value-tag.positive {
  color: #bbf7d0;
  background: rgba(22, 163, 74, 0.14);
  border-color: rgba(22, 163, 74, 0.55);
}

.value-tag.negative {
  color: #fecaca;
  background: rgba(220, 38, 38, 0.14);
  border-color: rgba(220, 38, 38, 0.6);
}

.metric-disclaimer {
  margin-top: 10px;
  padding: 10px 12px;
  border: 1px solid rgba(251, 191, 36, 0.24);
  border-radius: 10px;
  background: rgba(120, 53, 15, 0.18);
  color: #f8ddb0;
  font-size: 12px;
  line-height: 1.7;
}

.metric-disclaimer p {
  margin: 0;
}

.metric-disclaimer p + p {
  margin-top: 4px;
}

.metric-disclaimer-title {
  font-weight: 700;
  color: #fde68a;
}

.fund-base-placeholder {
  font-size: 13px;
  color: #9ca3af;
  line-height: 1.7;
}

/* 深色骨架屏（提升 UI 质感，避免“太白”突兀） */
.fund-base-skeleton :deep(.el-skeleton__item) {
  background-color: rgba(148, 163, 184, 0.12) !important;
  border-radius: 6px;
}

.fund-base-skeleton :deep(.el-skeleton__item::after) {
  background: linear-gradient(
    90deg,
    rgba(148, 163, 184, 0) 0%,
    rgba(148, 163, 184, 0.22) 50%,
    rgba(148, 163, 184, 0) 100%
  ) !important;
}

.chart-mask :deep(.el-skeleton__item) {
  background-color: rgba(148, 163, 184, 0.12) !important;
  border-radius: 6px;
}

.chart-mask :deep(.el-skeleton__item::after) {
  background: linear-gradient(
    90deg,
    rgba(148, 163, 184, 0) 0%,
    rgba(148, 163, 184, 0.22) 50%,
    rgba(148, 163, 184, 0) 100%
  ) !important;
}

.hint {
  font-size: 12px;
  color: #6b7280;
  margin-top: 4px;
}

/* 净值走势图 */
.nav-chart-card {
  min-height: 340px;
  display: flex;
  flex-direction: column;
}

.nav-chart-card :deep(.el-card__body) {
  flex: 1;
  display: flex;
  flex-direction: column;
}

.chart-wrapper {
  position: relative;
  flex: 1;
}

 .holding-card {
  min-height: 320px;
}

.holding-card-header {
  align-items: flex-start;
}

.holding-card-title-row {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

.quarter-tag {
  --el-tag-bg-color: rgba(148, 163, 184, 0.1);
  --el-tag-border-color: rgba(148, 163, 184, 0.24);
  --el-tag-text-color: #cbd5e1;
  font-weight: 500;
}

.holding-grid {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
  gap: 12px;
  align-items: stretch;
}

.position-panel,
.industry-panel {
  height: 278px;
  display: flex;
  flex-direction: column;
  border: 1px solid rgba(51, 65, 85, 0.85);
  border-radius: 12px;
  padding: 12px;
  background:
    linear-gradient(180deg, rgba(30, 41, 59, 0.32), rgba(15, 23, 42, 0.48)),
    rgba(15, 23, 42, 0.55);
  box-shadow: inset 0 1px 0 rgba(148, 163, 184, 0.05);
}

.panel-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 10px;
}

.panel-title {
  margin: 0;
  font-size: 12px;
  color: #9ca3af;
}

.panel-meta {
  font-size: 11px;
  color: #64748b;
}

.position-list-shell {
  flex: 1;
  min-height: 0;
  padding-right: 2px;
}

.position-list {
  height: 100%;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 6px;
  padding-right: 6px;
}

 .position-item {
  display: grid;
  grid-template-columns: 22px minmax(0, 1fr) auto;
  align-items: center;
  gap: 10px;
  padding: 8px 10px;
  border-radius: 10px;
  border: 1px solid rgba(59, 130, 246, 0.08);
  background: linear-gradient(180deg, rgba(30, 41, 59, 0.72), rgba(15, 23, 42, 0.9));
  transition: transform 0.18s ease, border-color 0.18s ease, background 0.18s ease;
}

.position-item:hover {
  transform: translateY(-1px);
  border-color: rgba(96, 165, 250, 0.35);
  background: linear-gradient(180deg, rgba(37, 99, 235, 0.18), rgba(15, 23, 42, 0.92));
}

.position-meta {
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.position-rank {
  width: 20px;
  height: 20px;
  border-radius: 999px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 11px;
  color: #dbeafe;
  background: rgba(37, 99, 235, 0.35);
}

 .position-name {
  font-size: 12px;
  color: #e5edff;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.position-code {
  font-size: 11px;
  color: #7dd3fc;
}

.position-ratio {
  font-size: 12px;
  color: #93c5fd;
}

 .holding-empty {
  flex: 1;
  min-height: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  text-align: center;
  font-size: 13px;
  color: #94a3b8;
}

.industry-chart-shell {
  flex: 1;
  min-height: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 10px;
  background: radial-gradient(circle at top, rgba(59, 130, 246, 0.12), transparent 58%);
}

.position-list::-webkit-scrollbar {
  width: 6px;
}

.position-list::-webkit-scrollbar-track {
  background: rgba(15, 23, 42, 0.35);
  border-radius: 999px;
}

.position-list::-webkit-scrollbar-thumb {
  background: linear-gradient(180deg, rgba(96, 165, 250, 0.72), rgba(59, 130, 246, 0.34));
  border-radius: 999px;
}

.position-list::-webkit-scrollbar-thumb:hover {
  background: linear-gradient(180deg, rgba(125, 211, 252, 0.82), rgba(59, 130, 246, 0.48));
}

.nav-chart {
  width: 100%;
  height: 260px;
}

.chart-mask {
  position: absolute;
  inset: 0;
  z-index: 2;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: radial-gradient(circle, rgba(15, 23, 42, 0.96), rgba(15, 23, 42, 0.96));
  border-radius: 10px;
  border: 1px dashed rgba(148, 163, 184, 0.6);
  text-align: center;
  color: #9ca3af;
}

/* 右侧 AI 面板 */
.ai-card {
  position: absolute;
  top: 0;
  right: 0;
  bottom: 0;
  left: 0;
  display: flex;
  flex-direction: column;
}

.ai-card :deep(.el-card__header) {
  flex-shrink: 0;
}

.ai-card :deep(.el-card__body) {
  flex: 1;
  min-height: 0;
  display: flex;
  flex-direction: column;
  padding: 14px 16px 16px;
}

.ai-panel {
  display: flex;
  flex-direction: column;
  gap: 10px;
  width: 100%;
  height: 100%;
  min-height: 0;
}

.chat-stream {
  flex: 1;
  min-height: 0;
  padding: 16px;
  overflow-y: auto;
  border-radius: 12px;
  border: 1px solid rgba(51, 65, 85, 0.9);
  background:
    radial-gradient(circle at top left, rgba(59, 130, 246, 0.12), transparent 60%),
    rgba(15, 23, 42, 0.94);
}

.chat-stream::-webkit-scrollbar {
  width: 8px;
}

.chat-stream::-webkit-scrollbar-track {
  background: rgba(15, 23, 42, 0.35);
  border-radius: 999px;
}

.chat-stream::-webkit-scrollbar-thumb {
  background: rgba(100, 116, 139, 0.58);
  border-radius: 999px;
}

.chat-stream::-webkit-scrollbar-thumb:hover {
  background: rgba(148, 163, 184, 0.72);
}

.chat-message-row {
  display: flex;
  margin-bottom: 10px;
  font-size: 13px;
}

.chat-message-row.ai {
  justify-content: flex-start;
}

.chat-message-row.user {
  justify-content: flex-end;
}

.avatar {
  width: 24px;
  height: 24px;
  border-radius: 999px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 11px;
  margin: 0 4px;
  background: radial-gradient(circle at top, #22c55e, #16a34a);
  color: #ecfdf5;
}

.avatar.user {
  background: radial-gradient(circle at top, #3b82f6, #1d4ed8);
  color: #eff6ff;
}

.message-bubble {
  max-width: 92%;
  padding: 12px 14px;
  border-radius: 14px;
  line-height: 1.85;
  word-break: break-word;
  white-space: normal;
}

.message-content {
  position: relative;
  font-size: 13px;
  color: inherit;
}

.message-content:deep(*:first-child) {
  margin-top: 0;
}

.message-content:deep(*:last-child) {
  margin-bottom: 0;
}

.message-content:deep(h1),
.message-content:deep(h2),
.message-content:deep(h3),
.message-content:deep(h4) {
  margin: 0 0 10px;
  line-height: 1.45;
  color: #f8fbff;
}

.message-content:deep(h1) {
  font-size: 20px;
}

.message-content:deep(h2) {
  position: relative;
  margin: 18px 0 14px;
  padding: 10px 14px 10px 16px;
  border-left: 4px solid rgba(125, 211, 252, 0.9);
  border-radius: 10px;
  background:
    linear-gradient(90deg, rgba(8, 47, 73, 0.78), rgba(15, 23, 42, 0.28) 72%),
    rgba(15, 23, 42, 0.72);
  box-shadow:
    inset 0 1px 0 rgba(186, 230, 253, 0.08),
    0 10px 24px rgba(2, 6, 23, 0.26);
  font-size: 17px;
  letter-spacing: 0.01em;
}

.message-content:deep(h3),
.message-content:deep(h4) {
  font-size: 15px;
}

.message-content:deep(p) {
  margin: 0 0 12px;
  line-height: 1.95;
  color: rgba(226, 232, 240, 0.96);
}

.message-content:deep(ul),
.message-content:deep(ol) {
  margin: 0 0 12px;
  padding-left: 18px;
}

.message-content:deep(li) {
  margin-bottom: 6px;
}

.message-content:deep(strong) {
  color: #dbeafe;
  font-weight: 700;
}

.message-content:deep(code) {
  padding: 1px 6px;
  border-radius: 6px;
  background: rgba(15, 23, 42, 0.78);
  color: #93c5fd;
  font-size: 12px;
}

.message-content:deep(blockquote) {
  margin: 0 0 12px;
  padding: 10px 12px;
  border-left: 3px solid rgba(96, 165, 250, 0.72);
  background: rgba(15, 23, 42, 0.4);
  color: #cbd5e1;
}

.message-title {
  margin-bottom: 8px;
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: #93c5fd;
}

.chat-message-row.ai .message-bubble {
  border-bottom-left-radius: 4px;
  background: rgba(15, 23, 42, 0.96);
  border: 1px solid rgba(55, 65, 81, 0.8);
  color: #e5e7eb;
}

.chat-message-row.user .message-bubble {
  border-bottom-right-radius: 4px;
  background: linear-gradient(135deg, #2563eb, #4f46e5);
  border: 1px solid rgba(191, 219, 254, 0.7);
  color: #f9fafb;
}

.message-bubble.pending {
  color: #bfdbfe;
  border-color: rgba(96, 165, 250, 0.38) !important;
  box-shadow: 0 0 0 1px rgba(59, 130, 246, 0.08), 0 0 24px rgba(37, 99, 235, 0.12);
}

.message-bubble.pending .message-content {
  color: #bfdbfe;
}

.message-bubble.pending .message-content:deep(p:first-child) {
  color: #dbeafe;
}

.message-bubble.pending .message-content:deep(p:first-child)::before {
  content: '';
  display: inline-block;
  width: 8px;
  height: 8px;
  margin-right: 8px;
  border-radius: 999px;
  background: currentColor;
  box-shadow: 0 0 0 0 rgba(147, 197, 253, 0.5);
  animation: thinkingPulse 1.4s ease-in-out infinite;
}

.message-bubble.streaming .message-content::after {
  content: '|';
  display: inline-block;
  margin-left: 2px;
  color: #7dd3fc;
  animation: caretBlink 0.9s step-end infinite;
}

.chat-message-row.is-diagnosis .message-bubble {
  width: 100%;
  max-width: 100%;
  padding: 14px 16px;
  border-radius: 16px;
  background: linear-gradient(180deg, rgba(8, 47, 73, 0.92), rgba(15, 23, 42, 0.96));
  border-color: rgba(59, 130, 246, 0.38);
  box-shadow: inset 0 1px 0 rgba(147, 197, 253, 0.08);
}

@keyframes thinkingPulse {
  0% {
    transform: scale(0.9);
    opacity: 0.45;
    box-shadow: 0 0 0 0 rgba(147, 197, 253, 0.45);
  }
  60% {
    transform: scale(1.15);
    opacity: 1;
    box-shadow: 0 0 0 8px rgba(147, 197, 253, 0);
  }
  100% {
    transform: scale(0.95);
    opacity: 0.6;
    box-shadow: 0 0 0 0 rgba(147, 197, 253, 0);
  }
}

@keyframes caretBlink {
  0%,
  45% {
    opacity: 1;
  }
  46%,
  100% {
    opacity: 0;
  }
}

.chat-empty {
  font-size: 12px;
  color: #6b7280;
  padding: 6px 0;
}

.chat-input-row {
  display: flex;
  align-items: flex-end;
  gap: 8px;
  margin-top: 6px;
  padding-top: 10px;
  border-top: 1px solid rgba(51, 65, 85, 0.82);
  flex-shrink: 0;
}

.chat-input {
  flex: 1;
  min-width: 0;
}

.chat-send-btn {
  flex: 0 0 auto;
}

.chat-disabled-tip {
  flex-shrink: 0;
  font-size: 11px;
  color: #6b7280;
}

@media (max-width: 1400px) {
  .content-grid {
    grid-template-columns: 1fr !important;
  }

  .resize-handle {
    display: none;
  }

  .page-hero {
    flex-direction: column;
    align-items: flex-start;
  }
}

@media (max-width: 960px) {
  .app-main {
    padding: 16px 16px 24px;
  }

  .search-bar {
    flex-wrap: wrap;
  }

  .search-input {
    max-width: none;
    width: 100%;
  }

  .holding-grid {
    grid-template-columns: 1fr;
  }

  .position-panel,
  .industry-panel {
    height: auto;
    min-height: 278px;
  }
}

/* Element Plus 主题适配 */
.search-bar :deep(.el-input__inner),
.chat-input :deep(.el-textarea__inner) {
  background-color: rgba(15, 23, 42, 0.9);
  border-color: rgba(55, 65, 81, 0.9);
  color: #e5edff;
}

.search-bar :deep(.el-input-group__prepend) {
  background-color: rgba(15, 23, 42, 0.9);
  border-color: rgba(55, 65, 81, 0.9);
  color: #9ca3af;
}

.search-bar :deep(.el-input__inner::placeholder),
.chat-input :deep(.el-textarea__inner::placeholder) {
  color: #6b7280;
}

:deep(.el-button--primary) {
  --el-button-bg-color: #2563eb;
  --el-button-border-color: #2563eb;
}

:deep(.el-button--success) {
  --el-button-bg-color: #16a34a;
  --el-button-border-color: #16a34a;
}
</style>

