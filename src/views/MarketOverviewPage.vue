<template>
  <el-container class="market-page">
    <el-main class="market-main">
      <!-- 顶部标题与操作区 -->
      <div class="market-header">
        <div class="market-header-text">
          <div class="title-row">
            <span class="pill-badge">大盘</span>
            <h2 class="page-title">市场大盘看板</h2>
          </div>
          <p class="page-subtitle">
            聚焦上证指数、沪深 300 等核心大盘走势，并结合今日涨跌家数与行业资金流向，快速判断当前市场温度与主线方向。
          </p>
        </div>
        <div class="market-header-actions">
          <el-button
            size="small"
            type="primary"
            plain
            :loading="marketRefreshLoading"
            @click="handleRefreshAll"
          >
            刷新今日概况
          </el-button>
          <span class="timestamp">
            数据时间：
            <span class="timestamp-value">{{ marketDataTimestamp }}</span>
          </span>
        </div>
      </div>

      <div class="market-command-strip">
        <div class="command-item">
          <span class="command-label">主导指数</span>
          <span class="command-value">{{ dominantIndexLabel }}</span>
          <span class="command-meta">{{ dominantIndexMeta }}</span>
        </div>
        <div class="command-item">
          <span class="command-label">市场热度</span>
          <span class="command-value">{{ marketHeatLabel }}</span>
          <span class="command-meta">{{ thermometer?.advanceCount ?? 0 }} / {{ thermometer?.declineCount ?? 0 }}</span>
        </div>
        <div class="command-item">
          <span class="command-label">资金焦点</span>
          <span class="command-value">{{ topFlowSectorLabel }}</span>
          <span class="command-meta">{{ topFlowSectorMeta }}</span>
        </div>
        <div class="command-item">
          <span class="command-label">题材风口</span>
          <span class="command-value">{{ topConceptLabel }}</span>
          <span class="command-meta">{{ topConceptMeta }}</span>
        </div>
      </div>

            <!-- 上半区：指数走势 + 市场温度计 -->
      <el-row :gutter="14" class="top-row">
        <el-col :span="15">
          <el-card
            class="card index-trend-card"
            shadow="hover"
            v-loading="marketOverviewLoading"
            element-loading-background="rgba(2, 6, 23, 0.85)"
            element-loading-text="数据链路同步中..."
            element-loading-spinner="el-icon-loading"
          >
            <template #header>
              <div class="card-header">
                <div class="card-header-main">
                  <span>核心指数走势</span>
                  <span class="card-header-sub">
                    上证指数 &nbsp;·&nbsp; 沪深 300 近 3 个月日线表现（真实接口 + 自动降级）
                  </span>
                </div>
              </div>
            </template>

            <div class="index-trend-body">
              <div
                ref="trendChartRef"
                class="index-chart"
              ></div>

              <div class="index-quick-stats">
                <div
                  v-for="snap in marketCards"
                  :key="snap.code"
                  class="index-stat-item"
                >
                  <div class="index-name-row">
                    <span class="index-name">{{ snap.name }}</span>
                    <span class="index-code">{{ snap.code }}</span>
                  </div>
                  <div class="index-value-row">
                    <span class="index-last">
                      {{ snap.last.toFixed(2) }}
                    </span>
                    <span
                      class="index-change"
                      :class="snap.changePercent > 0 ? 'positive' : snap.changePercent < 0 ? 'negative' : 'neutral'"
                    >
                      {{ snap.changePercent > 0 ? '↑' : snap.changePercent < 0 ? '↓' : '→' }} {{ snap.changeAmount >= 0 ? '+' : '' }}{{ snap.changeAmount.toFixed(2) }}
                      <span class="change-amount">
                        {{ formatPercent(snap.changePercent) }}
                      </span>
                    </span>
                  </div>
                  <div class="index-extra-row">
                    <span>开: {{ snap.open.toFixed(2) }}</span>
                    <span>昨收: {{ snap.prevClose.toFixed(2) }}</span>
                    <span>高: {{ snap.high.toFixed(2) }}</span>
                    <span>低: {{ snap.low.toFixed(2) }}</span>
                    <span>成交额: {{ formatYiAmount(snap.amount) }}</span>
                  </div>
                </div>
              </div>
            </div>
          </el-card>
        </el-col>

        <el-col :span="9">
          <el-card
            class="card thermometer-card compact-card"
            shadow="hover"
            v-loading="marketTemperatureLoading"
            element-loading-background="rgba(2, 6, 23, 0.85)"
            element-loading-text="数据链路同步中..."
            element-loading-spinner="el-icon-loading"
          >
            <template #header>
              <div class="card-header">
                <div class="card-header-main">
                  <span>今日市场温度计</span>
                  <span class="card-header-sub">
                    涨跌家数 · 情绪分位 · 风险偏好
                  </span>
                </div>
              </div>
            </template>

            <div class="thermometer-body" v-if="thermometer">
              <div class="thermometer-main">
                <div class="thermometer-chart-shell">
                  <div
                    ref="thermometerChartRef"
                    class="thermometer-chart"
                  ></div>
                </div>

                <div class="thermometer-metrics">
                  <div class="metric-row">
                    <span class="metric-label">上涨家数</span>
                    <span class="metric-value positive">
                      {{ thermometer.advanceCount }}
                    </span>
                  </div>
                  <div class="metric-row">
                    <span class="metric-label">下跌家数</span>
                    <span class="metric-value negative">
                      {{ thermometer.declineCount }}
                    </span>
                  </div>
                  <div class="metric-row">
                    <span class="metric-label">平盘家数</span>
                    <span class="metric-value neutral">
                      {{ thermometer.flatCount }}
                    </span>
                  </div>
                  <div class="metric-row">
                    <span class="metric-label">涨跌比</span>
                    <span class="metric-value">
                      {{ advanceDeclineRatioText }}
                    </span>
                  </div>
                </div>
              </div>

              <div class="thermometer-comment-shell">
                <div class="thermometer-comment-kicker">
                  AI 今日总结
                  <span class="thermometer-source-chip" :class="thermometerSourceClass">
                    {{ thermometerSourceLabel }}
                  </span>
                  <span v-if="temperatureSummaryGeneratedAtText !== '--'" class="thermometer-comment-time">
                    {{ temperatureSummaryGeneratedAtText }}
                  </span>
                </div>
                <div class="thermometer-comment">
                  {{ thermometerSubText }}
                </div>
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>

      <!-- 下半区：行业资金流向 + 市场快照 -->
      <el-row :gutter="14" class="bottom-row bottom-row-balanced" style="align-items: stretch;">
        <el-col :span="15" class="bottom-left-col">
          <el-card
            class="card sector-flow-card"
            shadow="hover"
            v-loading="sectorFlowsLoading"
            element-loading-background="rgba(2, 6, 23, 0.85)"
            element-loading-text="数据链路同步中..."
            element-loading-spinner="el-icon-loading"
          >
            <template #header>
              <div class="card-header">
                <div class="card-header-main">
                  <span>行业资金流向</span>
                  <span class="card-header-sub">
                    重点关注资金净流入/流出板块，辅助判断当日主线与轮动
                  </span>
                </div>
              </div>
            </template>

            <div class="sector-flow-body">
              <div
                ref="sectorFlowChartRef"
                class="sector-flow-chart"
              ></div>
            </div>
          </el-card>
        </el-col>

        <el-col :span="9" class="bottom-right-col">
          <div class="right-stack">
            <el-card
              class="card hot-concepts-card compact-card"
              shadow="hover"
              v-loading="hotConceptsLoading"
              element-loading-background="rgba(2, 6, 23, 0.85)"
              element-loading-text="数据链路同步中..."
              element-loading-spinner="el-icon-loading"
            >
              <template #header>
                <div class="card-header">
                  <div class="card-header-main">
                    <span>今日题材风口</span>
                    <span class="card-header-sub">
                      热门概念双列雷达 · 强弱切换 · 赛博盘口脉冲
                    </span>
                  </div>
                </div>
              </template>

              <div class="hot-concepts-body">
                <div
                  v-for="concept in hotConcepts"
                  :key="concept.name"
                  class="hot-concept-badge"
                  :class="concept.changeRate >= 0 ? 'is-up' : 'is-down'"
                >
                  <span class="hot-concept-name">{{ concept.name }}</span>
                  <span class="hot-concept-rate">{{ formatConceptRate(concept.changeRate) }}</span>
                </div>
              </div>
            </el-card>

            <el-card class="card snapshot-card terminal-card" shadow="hover">
              <template #header>
                <div class="card-header">
                  <div class="card-header-main">
                    <span>AI 操盘手复盘终端</span>
                    <span class="card-header-sub">
                      终端化复盘播报 · AI 语境融合 · 打字机流式呈现
                    </span>
                  </div>
                </div>
              </template>

              <div
                class="snapshot-body"
                v-loading="marketAnalysisLoading"
                element-loading-background="rgba(2, 6, 23, 0.85)"
                element-loading-text="数据链路同步中..."
                element-loading-spinner="el-icon-loading"
              >
                <div v-if="marketAnalysis" class="snapshot-terminal">
                  <div class="snapshot-terminal-bar">
                    <div class="snapshot-terminal-status">
                      <span class="snapshot-terminal-dot"></span>
                      <span class="snapshot-terminal-label">AI Market Agent Active</span>
                    </div>
                    <span class="snapshot-generated-at">{{ snapshotGeneratedAtText }}</span>
                  </div>

                  <div class="snapshot-terminal-screen">
                    <div class="snapshot-terminal-intro">POST-MARKET RECAP / LIVE SYNTHESIS</div>
                    <div class="snapshot-terminal-report">
                      <template v-if="marketRecapSections.length">
                        <div
                          v-for="(section, index) in marketRecapSections"
                          :key="section.label"
                          class="snapshot-terminal-line"
                        >
                          <span class="ai-badge">{{ `${section.label}：` }}</span>
                          <span class="snapshot-terminal-copy">
                            {{ typedMarketRecapSections[index] || '' }}
                          </span>
                        </div>
                      </template>
                      <template v-else>
                        正在生成盘后分析...
                      </template>
                      <span class="snapshot-terminal-cursor"></span>
                    </div>
                  </div>
                </div>

                <div v-else-if="marketModulesReady" class="snapshot-empty-state">
                  <div class="snapshot-empty-title">AI 复盘终端暂不可用</div>
                  <div class="snapshot-empty-desc">
                    暂未获取到后端分析，请稍后刷新重试。
                  </div>
                </div>
              </div>
            </el-card>
          </div>
        </el-col>
      </el-row>
    </el-main>
  </el-container>
</template>

<script setup lang="ts">
import {
  ref,
  shallowRef,
  computed,
  onMounted,
  onBeforeUnmount,
  watch,
  nextTick
} from 'vue';
import * as echarts from 'echarts';
import {
  fetchHotConcepts as requestHotConcepts,
  fetchMarketAnalysis as requestMarketAnalysis,
  fetchMarketOverview as requestMarketOverview,
  fetchMarketTemperature as requestMarketTemperature,
  fetchMarketTrend as requestMarketTrend,
  fetchSectorFlows as requestSectorFlows,
  type HotConcept,
  type IndexTrendApiItem,
  type IntensityLevel,
  type MarketAnalysis,
  type MarketOverviewApiItem,
  type MarketTemperatureApiData,
  type SectorFlow
} from '../api/market';

interface IndexSeriesPoint {
  date: string;
  shClose: number;
  hs300Close: number;
}

interface IndexSnapshot {
  code: string;
  name: string;
  last: number;
  changePercent: number;
  changeAmount: number;
  open: number;
  prevClose: number;
  high: number;
  low: number;
  amount: number;
}

interface MarketThermometer {
  heatScore: number; // 0-100
  level: string;
  advanceCount: number;
  declineCount: number;
  flatCount: number;
  comment: string;
  summary: string;
  summaryGeneratedAt: string;
  dataSource: 'real' | 'fallback';
}

interface MarketRecapSection {
  label: string;
  content: string;
  tone: "primary" | "positive" | "warning";
}

const trendChartRef = ref<HTMLDivElement | null>(null);
const thermometerChartRef = ref<HTMLDivElement | null>(null);
const sectorFlowChartRef = ref<HTMLDivElement | null>(null);
const trendChartInstance = ref<echarts.ECharts | null>(null);
const thermometerChartInstance = shallowRef<echarts.ECharts | null>(null);
const sectorFlowChartInstance = shallowRef<echarts.ECharts | null>(null);
const sectorFlowResizeObserver = ref<ResizeObserver | null>(null);

const indexSeries = ref<IndexSeriesPoint[]>([]);
const marketCards = ref<IndexSnapshot[]>([]);
const thermometer = ref<MarketThermometer | null>(null);
const sectorFlows = ref<SectorFlow[]>([]);
const hotConcepts = ref<HotConcept[]>([]);
const marketAnalysis = ref<MarketAnalysis | null>(null);
const lastSuccessfulMarketAnalysis = ref<MarketAnalysis | null>(null);
const marketOverviewLoading = ref(false);
const indexTrendLoading = ref(false);
const marketTemperatureLoading = ref(false);
const sectorFlowsLoading = ref(false);
const hotConceptsLoading = ref(false);
const marketAnalysisLoading = ref(false);
const marketDataTimestamp = ref('-');
const marketModulesReady = ref(false);
const typedMarketRecapText = ref('');
const typedMarketRecapSections = ref<string[]>([]);
const marketRecapTypingTimer = ref<number | null>(null);

const marketRefreshLoading = computed(() =>
  marketOverviewLoading.value ||
  indexTrendLoading.value ||
  marketTemperatureLoading.value ||
  sectorFlowsLoading.value ||
  hotConceptsLoading.value ||
  marketAnalysisLoading.value
);

const updateMarketTimestamp = (): void => {
  marketDataTimestamp.value = new Date().toLocaleString('zh-CN', {
    hour12: false
  });
};

const intensityTextMap: Record<IntensityLevel, string> = {
  strong: '趋势明确',
  medium: '中性震荡',
  weak: '轻微流向'
};

const advanceDeclineRatioText = computed(() => {
  if (!thermometer.value) return '-';
  const total =
    thermometer.value.advanceCount +
    thermometer.value.declineCount +
    thermometer.value.flatCount;
  if (!total) return '-';
  const ratio =
    total === 0
      ? 0
      : thermometer.value.advanceCount /
        (thermometer.value.declineCount || 1);
  return `${ratio.toFixed(2)} : 1`;
});

const thermometerSubText = computed(() => {
  const currentThermometer = thermometer.value;
  if (!currentThermometer) {
    return '多空力量相对均衡，指数与个股表现分化，适合精选赛道与个股。';
  }

  const summary = currentThermometer.summary?.trim();
  if (summary) {
    return summary;
  }

  const safeAdvanceCount = Number(currentThermometer.advanceCount) || 0;
  const safeDeclineCount = Number(currentThermometer.declineCount) || 0;
  const ratio = safeDeclineCount <= 0
    ? (safeAdvanceCount > 0 ? Number.POSITIVE_INFINITY : 1)
    : safeAdvanceCount / safeDeclineCount;

  if (ratio > 1.5) {
    return '市场情绪高涨，多方占据绝对主导，赚钱效应显著。';
  }

  if (ratio < 0.7) {
    return '市场情绪低迷，空方力量强势，建议控制仓位防范风险。';
  }

  return '多空力量相对均衡，指数与个股表现分化，适合精选赛道与个股。';
});

const temperatureSummaryGeneratedAtText = computed(() =>
  thermometer.value?.summaryGeneratedAt?.trim() || '--'
);

const thermometerSourceLabel = computed(() => {
  if (!thermometer.value) {
    return 'UNKNOWN';
  }

  return thermometer.value.dataSource === 'real' ? 'REAL' : 'FALLBACK';
});

const thermometerSourceClass = computed(() =>
  thermometer.value?.dataSource === 'real' ? 'is-real' : 'is-fallback'
);

const formatPercent = (v: number) =>
  `${(v * 100).toFixed(2)}%`;

const formatYiAmount = (amountInYi: number) => {
  const normalizedAmount = Number.isFinite(Number(amountInYi)) ? Number(amountInYi) : 0;
  return `${normalizedAmount.toFixed(2)} 亿`;
};

const formatAmount = (amount: number) => {
  const normalizedAmount = Number.isFinite(Number(amount)) ? Number(amount) : 0;
  return `${(normalizedAmount / 1e8).toFixed(2)} 亿`;
};

const formatSignedYiAmount = (amount: number): string => {
  const normalizedAmount = Number.isFinite(Number(amount)) ? Number(amount) : 0;
  const sign = normalizedAmount > 0 ? '+' : normalizedAmount < 0 ? '-' : '';
  return `${sign}${(Math.abs(normalizedAmount) / 1e8).toFixed(2)} 亿`;
};

const formatConceptRate = (value: number): string => {
  const safeValue = Number.isFinite(Number(value)) ? Number(value) : 0;
  return `${safeValue >= 0 ? '+' : ''}${safeValue.toFixed(2)}%`;
};

const dominantIndexLabel = computed(() => {
  if (!marketCards.value.length) {
    return '暂无信号';
  }

  return [...marketCards.value].sort(
    (current, next) => next.changePercent - current.changePercent
  )[0].name;
});

const dominantIndexMeta = computed(() => {
  if (!marketCards.value.length) {
    return '--';
  }

  const dominantIndex = [...marketCards.value].sort(
    (current, next) => next.changePercent - current.changePercent
  )[0];

  return `${formatPercent(dominantIndex.changePercent)} · ${dominantIndex.last.toFixed(2)}`;
});

const marketHeatLabel = computed(() => {
  if (!thermometer.value) {
    return '情绪待定';
  }

  return `${thermometer.value.level} · ${thermometer.value.heatScore}`;
});

const topFlowSectorLabel = computed(() => {
  if (!sectorFlows.value.length) {
    return '暂无焦点';
  }

  return [...sectorFlows.value].sort(
    (current, next) => Math.abs(next.netInflow) - Math.abs(current.netInflow)
  )[0].name;
});

const topFlowSectorMeta = computed(() => {
  if (!sectorFlows.value.length) {
    return '等待资金流更新';
  }

  const topFlowSector = [...sectorFlows.value].sort(
    (current, next) => Math.abs(next.netInflow) - Math.abs(current.netInflow)
  )[0];

  return `${topFlowSector.direction === 'in' ? '净流入' : '净流出'} ${formatSignedYiAmount(topFlowSector.netInflow)}`;
});

const topConceptLabel = computed(() => hotConcepts.value[0]?.name || '题材轮动中');

const topConceptMeta = computed(() => {
  const strongestConcept = hotConcepts.value[0];
  if (!strongestConcept) {
    return '等待题材榜更新';
  }

  return formatConceptRate(strongestConcept.changeRate);
});

const snapshotGeneratedAtText = computed(() =>
  marketAnalysis.value?.generatedAt?.trim() || '--:--:--'
);

const marketRecapSections = computed<MarketRecapSection[]>(() => {
  if (!marketAnalysis.value) {
    return [];
  }

  const dominantIndex = marketAnalysis.value.dominantIndex?.trim() || '暂无主导指数线索。';
  const sentimentComment = marketAnalysis.value.sentiment?.comment?.trim() || '暂无情绪扫描结果。';
  const styleBias = marketAnalysis.value.styleBias?.trim() || '暂无风格偏好结论。';
  const riskHint = marketAnalysis.value.riskHint?.trim() || '暂无风险提示。';

  return [
    {
      label: '大盘主导',
      content: `本日市场由 ${dominantIndex} 领涨。`,
      tone: 'primary'
    },
    {
      label: '情绪扫描',
      content: sentimentComment,
      tone: 'positive'
    },
    {
      label: '风格偏好',
      content: styleBias,
      tone: 'primary'
    },
    {
      label: '风险预警',
      content: riskHint,
      tone: 'warning'
    }
  ];
});

const marketRecapText = computed(() =>
  marketRecapSections.value
    .map((section) => `${section.label}： ${section.content}`)
    .join('\n\n')
);

const stopMarketRecapTyping = (): void => {
  if (marketRecapTypingTimer.value !== null) {
    window.clearTimeout(marketRecapTypingTimer.value);
    marketRecapTypingTimer.value = null;
  }
};

const startMarketRecapTyping = (content: string): void => {
  stopMarketRecapTyping();
  typedMarketRecapText.value = '';
  typedMarketRecapSections.value = marketRecapSections.value.map(() => '');

  if (!content || !marketRecapSections.value.length) {
    return;
  }

  let charIndex = 0;

  const pushNextCharacter = () => {
    typedMarketRecapText.value = content.slice(0, charIndex + 1);

    let consumedLength = 0;
    typedMarketRecapSections.value = marketRecapSections.value.map((section) => {
      const sectionText = `${section.label}： ${section.content}`;
      const visibleSection = typedMarketRecapText.value.slice(consumedLength, consumedLength + sectionText.length);
      consumedLength += sectionText.length + 2;
      return visibleSection.replace(`${section.label}： `, '');
    });

    charIndex += 1;

    if (charIndex >= content.length) {
      marketRecapTypingTimer.value = null;
      return;
    }

    const delay = 34 + Math.floor(Math.random() * 16);
    marketRecapTypingTimer.value = window.setTimeout(pushNextCharacter, delay);
  };

  pushNextCharacter();
};

const buildIndexSnapshotsFromApi = (items: MarketOverviewApiItem[]): IndexSnapshot[] => {
  const codeMap: Record<string, string> = {
    上证指数: '000001.SH',
    深证成指: '399001.SZ',
    创业板指: '399006.SZ',
    沪深300: '000300.SH'
  };

  return items.map((item) => {
    const safeLatest = Number.isFinite(Number(item.latest)) ? Number(item.latest) : 0;
    const safeChangeAmount = Number.isFinite(Number(item.change)) ? Number(item.change) : 0;
    const safeChangePercent = Number.isFinite(Number(item.changeRate)) ? Number(item.changeRate) / 100 : 0;
    const safeOpen = Number.isFinite(Number(item.open)) && Number(item.open) > 0
      ? Number(item.open)
      : safeLatest - safeChangeAmount;
    const safePrevClose = Number.isFinite(Number(item.prevClose)) && Number(item.prevClose) > 0
      ? Number(item.prevClose)
      : safeLatest - safeChangeAmount;
    const derivedHigh = Math.max(safeLatest, safeOpen, safePrevClose);
    const derivedLow = Math.min(safeLatest, safeOpen, safePrevClose);
    const safeHigh = Number.isFinite(Number(item.high)) && Number(item.high) > 0
      ? Math.max(Number(item.high), derivedHigh)
      : derivedHigh;
    const safeLow = Number.isFinite(Number(item.low)) && Number(item.low) > 0
      ? Math.min(Number(item.low), derivedLow)
      : derivedLow;

    return {
      code: codeMap[item.name] || item.name,
      name: item.name,
      last: Number(safeLatest.toFixed(2)),
      changePercent: Number(safeChangePercent.toFixed(6)),
      changeAmount: Number(safeChangeAmount.toFixed(2)),
      open: Number(safeOpen.toFixed(2)),
      prevClose: Number(safePrevClose.toFixed(2)),
      high: Number(safeHigh.toFixed(2)),
      low: Number(safeLow.toFixed(2)),
      amount: Number.isFinite(Number(item.amount)) ? Number(item.amount) : 0
    };
  });
};

const createMockThermometer = (): MarketThermometer => {
  const advance = 2300 + Math.floor(Math.random() * 500);
  const decline = 1700 + Math.floor(Math.random() * 500);
  const flat = 300 + Math.floor(Math.random() * 200);
  const total = advance + decline + flat;
  const heatScoreRaw = (advance / total) * 100;
  const heatScore = Math.round(
    Math.min(98, Math.max(10, heatScoreRaw + (Math.random() - 0.5) * 10))
  );

  let level = '中性';
  if (heatScore >= 80) level = '过热';
  else if (heatScore >= 65) level = '偏热';
  else if (heatScore <= 35) level = '偏冷';
  else if (heatScore <= 20) level = '冰点';

  let comment =
    '多空力量相对均衡，指数与个股表现分化，适合精选赛道与个股。';
  if (heatScore >= 80) {
    comment =
      '情绪明显亢奋，涨停与高换手个股增多，短期需警惕题材轮动与获利回吐。';
  } else if (heatScore >= 65) {
    comment =
      '多头占优，赚钱效应较好，资金更偏好进攻型板块，但需控制整体仓位节奏。';
  } else if (heatScore <= 35) {
    comment =
      '市场偏冷，情绪低迷，优质资产估值有望逐步显现，适合耐心分批布局。';
  }

  return {
    heatScore,
    level,
    advanceCount: advance,
    declineCount: decline,
    flatCount: flat,
    comment,
    summary: '',
    summaryGeneratedAt: '',
    dataSource: 'fallback'
  };
};


const mapTemperatureApiToView = (
  payload: MarketTemperatureApiData
): MarketThermometer => {
  const advanceCount = Number.isFinite(Number(payload.advanceCount)) ? Number(payload.advanceCount) : 0;
  const declineCount = Number.isFinite(Number(payload.declineCount)) ? Number(payload.declineCount) : 0;
  const flatCount = Number.isFinite(Number(payload.flatCount)) ? Number(payload.flatCount) : 0;
  const ratio = Number.isFinite(Number(payload.advanceDeclineRatio)) ? Number(payload.advanceDeclineRatio) : 1;
  const total = advanceCount + declineCount + flatCount;
  const baseScore = total > 0 ? (advanceCount / total) * 100 : 50;
  const heatScore = Math.max(0, Math.min(100, Math.round(baseScore)));

  let level = '中性';
  if (heatScore >= 80) {
    level = '过热';
  } else if (heatScore >= 65) {
    level = '偏热';
  } else if (heatScore <= 20) {
    level = '冰点';
  } else if (heatScore <= 35) {
    level = '偏冷';
  }

  let comment = `当前涨跌比约 ${ratio.toFixed(2)}:1，建议保持仓位纪律并聚焦确定性主线。`;
  if (heatScore >= 80) {
    comment = '情绪偏亢奋，短线波动放大，注意追高风险与止盈节奏。';
  } else if (heatScore >= 65) {
    comment = '多头占优，赚钱效应较好，但需警惕板块轮动带来的回撤。';
  } else if (heatScore <= 35) {
    comment = '市场偏冷，建议优先关注低估值与现金流稳健方向。';
  }

  return {
    heatScore,
    level,
    advanceCount,
    declineCount,
    flatCount,
    comment,
    summary: payload.summary?.trim() || '',
    summaryGeneratedAt: payload.summaryGeneratedAt?.trim() || '',
    dataSource: 'real'
  };
};

const createMockSectorFlows = (): SectorFlow[] => {
  const baseSectors: SectorFlow[] = [
    { name: '半导体与芯片设计', netInflow: 120e8, direction: 'in', intensity: 'strong' },
    { name: '医药生物与创新药', netInflow: 98e8, direction: 'in', intensity: 'strong' },
    { name: '算力基础设施', netInflow: 76e8, direction: 'in', intensity: 'medium' },
    { name: '机器人与高端制造', netInflow: 56e8, direction: 'in', intensity: 'medium' },
    { name: '高股息红利（电力/公用事业）', netInflow: 32e8, direction: 'in', intensity: 'weak' },
    { name: '券商与资本市场', netInflow: -45e8, direction: 'out', intensity: 'strong' },
    { name: '可选消费（家电/汽车）', netInflow: -52e8, direction: 'out', intensity: 'strong' },
    { name: '地产链', netInflow: -39e8, direction: 'out', intensity: 'medium' },
    { name: '白酒与食品饮料', netInflow: -28e8, direction: 'out', intensity: 'medium' },
    { name: '港口航运', netInflow: -19e8, direction: 'out', intensity: 'weak' }
  ];

  return baseSectors.map((s) => {
    const noise = (Math.random() - 0.5) * Math.abs(s.netInflow) * 0.12;
    return {
      ...s,
      netInflow: Math.round(s.netInflow + noise)
    };
  });
};

const createMockHotConcepts = (): HotConcept[] => [
  { name: '算力租赁', changeRate: 6.82 },
  { name: 'AI 手机', changeRate: 5.96 },
  { name: '铜缆高速连接', changeRate: 5.24 },
  { name: '创新药', changeRate: 4.61 },
  { name: '机器人执行器', changeRate: 3.92 },
  { name: '低空经济', changeRate: 3.48 }
];

const createFallbackMarketAnalysis = (): MarketAnalysis => {
  const safeThermometer = thermometer.value ?? createMockThermometer();
  const safeSectorFlows = sectorFlows.value.length ? sectorFlows.value : createMockSectorFlows();
  const bestIndex = marketCards.value.length
    ? [...marketCards.value].sort((a, b) => b.changePercent - a.changePercent)[0]
    : null;
  const topInflow = safeSectorFlows.find((item) => item.direction === 'in');
  const topOutflow = safeSectorFlows.find((item) => item.direction === 'out');
  const ratioValue = safeThermometer.declineCount > 0
    ? Number((safeThermometer.advanceCount / safeThermometer.declineCount).toFixed(2))
    : safeThermometer.advanceCount > 0
      ? Number(safeThermometer.advanceCount.toFixed(2))
      : 0;

  return {
    dominantIndex: bestIndex
      ? `${bestIndex.name} · ${formatPercent(bestIndex.changePercent)}`
      : '暂无主导指数洞察',
    sentiment: {
      level: safeThermometer.level,
      score: safeThermometer.heatScore,
      advanceDeclineRatio: ratioValue,
      comment: safeThermometer.comment
    },
    styleBias: topInflow
      ? `当前资金偏向 ${topInflow.name} 方向，可继续观察主线持续性。`
      : '暂无清晰风格偏好，建议继续跟踪资金轮动。',
    riskHint: topOutflow
      ? `需留意 ${topOutflow.name} 的资金流出压力，短线避免在高波动位置追价。`
      : '短线以控制仓位和节奏为主，等待更明确的市场确认信号。',
    generatedAt: new Date().toLocaleString('zh-CN', { hour12: false })
  };
};

const buildSectorLabel = (label: string): string => {
  const normalizedLabel = label.trim();
  if (normalizedLabel.length <= 10) {
    return normalizedLabel;
  }

  const segments: string[] = [];
  for (let index = 0; index < normalizedLabel.length; index += 9) {
    segments.push(normalizedLabel.slice(index, index + 9));
  }

  return segments.join('\n');
};

const buildSectorFlowChartOption = (
  data: SectorFlow[]
): echarts.EChartsOption => {
  const categories = data.map((item) => item.name);
  const axisLabels = categories.map((item) => buildSectorLabel(item));
  const valuesInYi = data.map((item) => Number((item.netInflow / 1e8).toFixed(2)));

  return {
    backgroundColor: 'transparent',
    animationDuration: 700,
    animationEasing: 'cubicOut',
    grid: {
      left: 8,
      right: 92,
      top: 12,
      bottom: 8,
      containLabel: true
    },
    xAxis: {
      type: 'value',
      show: false,
      splitLine: {
        show: false
      },
      axisLine: {
        show: false
      },
      axisTick: {
        show: false
      },
      axisLabel: {
        show: false
      }
    },
    yAxis: {
      type: 'category',
      inverse: true,
      data: axisLabels,
      axisLine: {
        show: false
      },
      axisTick: {
        show: false
      },
      splitLine: {
        show: false
      },
      axisLabel: {
        color: '#D9E4F8',
        fontSize: 15,
        fontWeight: 700,
        lineHeight: 18,
        margin: 20,
        width: 176,
        overflow: 'break'
      }
    },
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'shadow'
      },
      backgroundColor: 'rgba(2, 6, 23, 0.96)',
      borderColor: 'rgba(148, 163, 184, 0.18)',
      borderWidth: 1,
      textStyle: {
        color: '#E5EDFF',
        fontSize: 12
      },
      formatter: (params: Array<{ axisValue: string; data: number }>) => {
        const current = params[0];
        return `${current.axisValue}<br/>主力净流向：${formatSignedYiAmount(current.data * 1e8)}`;
      }
    },
    series: [
      {
        type: 'bar',
        data: valuesInYi,
        barWidth: 22,
        barCategoryGap: '34%',
        label: {
          show: true,
          fontSize: 14,
          fontWeight: 800,
          color: '#E2E8F0',
          formatter: (params: { value: number }) => formatSignedYiAmount(Number(params.value) * 1e8),
          position: (params: { value: number }) => (Number(params.value) >= 0 ? 'right' : 'left'),
          distance: 10
        },
        itemStyle: {
          borderRadius: (params: { data: number }) => (
            Number(params.data) >= 0 ? [0, 4, 4, 0] : [4, 0, 0, 4]
          ),
          color: (params: { data: number }) => {
            const isInflow = Number(params.data) >= 0;
            return new (echarts as any).graphic.LinearGradient(
              isInflow ? 0 : 1,
              0,
              isInflow ? 1 : 0,
              0,
              isInflow
                ? [
                    { offset: 0, color: 'rgba(246, 70, 93, 0.16)' },
                    { offset: 0.42, color: 'rgba(246, 70, 93, 0.68)' },
                    { offset: 1, color: '#F6465D' }
                  ]
                : [
                    { offset: 0, color: 'rgba(46, 189, 133, 0.16)' },
                    { offset: 0.42, color: 'rgba(46, 189, 133, 0.68)' },
                    { offset: 1, color: '#2EBD85' }
                  ]
            );
          }
        }
      }
    ]
  };
};

const initSectorFlowChart = async (): Promise<void> => {
  await nextTick();
  const chartDom = sectorFlowChartRef.value;
  if (!chartDom) return;
  if (!chartDom.offsetWidth || !chartDom.offsetHeight) return;
  if (sectorFlowChartInstance.value) {
    sectorFlowChartInstance.value.dispose();
    sectorFlowChartInstance.value = null;
  }
  sectorFlowChartInstance.value = echarts.init(chartDom);
  if (!sectorFlows.value.length) {
    sectorFlowChartInstance.value.clear();
    return;
  }
  setChartOptionSafely(sectorFlowChartInstance.value, buildSectorFlowChartOption(sectorFlows.value));
};

const syncSectorFlowChart = async (): Promise<void> => {
  await nextTick();
  const chart = sectorFlowChartInstance.value;
  const chartDom = sectorFlowChartRef.value;

  if (!chartDom) return;

  if (!sectorFlows.value.length) {
    if (chart) {
      chart.clear();
    }
    return;
  }

  if (!chart) {
    await initSectorFlowChart();
    return;
  }

  setChartOptionSafely(chart, buildSectorFlowChartOption(sectorFlows.value));
};

const resizeSectorFlowChart = (): void => {
  if (sectorFlowChartInstance.value) {
    sectorFlowChartInstance.value.resize();
  }
};

const initSectorFlowResizeObserver = (): void => {
  const chartDom = sectorFlowChartRef.value;
  if (!chartDom || typeof ResizeObserver === "undefined") {
    return;
  }

  const body = chartDom.parentElement;
  if (!body) {
    return;
  }

  sectorFlowResizeObserver.value?.disconnect();
  sectorFlowResizeObserver.value = new ResizeObserver(() => {
    resizeSectorFlowChart();
  });
  sectorFlowResizeObserver.value.observe(body);
};

const disposeSectorFlowChart = (): void => {
  sectorFlowResizeObserver.value?.disconnect();
  sectorFlowResizeObserver.value = null;
  if (sectorFlowChartInstance.value) {
    sectorFlowChartInstance.value.dispose();
    sectorFlowChartInstance.value = null;
  }
};

const buildThermometerChartOption = (
  data: MarketThermometer,
  ratioText: string
): echarts.EChartsOption => {
  const safeTotal = Math.max(
    0,
    data.advanceCount + data.declineCount + data.flatCount
  );
  const chartData = [
    {
      value: data.advanceCount,
      name: '上涨家数',
      itemStyle: {
        color: '#F6465D',
        shadowBlur: 16,
        shadowColor: 'rgba(246, 70, 93, 0.28)',
        borderRadius: 4,
        borderColor: '#000',
        borderWidth: 2
      }
    },
    {
      value: data.declineCount,
      name: '下跌家数',
      itemStyle: {
        color: '#2EBD85',
        borderRadius: 4,
        borderColor: '#000',
        borderWidth: 2
      }
    },
    {
      value: data.flatCount,
      name: '平盘家数',
      itemStyle: {
        color: '#8B949E',
        borderRadius: 4,
        borderColor: '#000',
        borderWidth: 2
      }
    }
  ].filter((item) => item.value > 0);

  return {
    backgroundColor: 'transparent',
    animationDuration: 700,
    animationEasing: 'cubicOut',
    tooltip: {
      trigger: 'item',
      backgroundColor: 'rgba(2, 6, 23, 0.96)',
      borderColor: 'rgba(148, 163, 184, 0.22)',
      borderWidth: 1,
      textStyle: {
        color: '#E5EDFF',
        fontSize: 12
      },
      formatter: (params: { name: string; value: number; percent: number }) => {
        return `${params.name}<br/>家数：${params.value}<br/>占比：${params.percent.toFixed(1)}%`;
      }
    },
    graphic: [
      {
        type: 'text',
        left: 'center',
        top: '42%',
        style: {
          text: ratioText,
          fill: '#F8FAFC',
          fontSize: 24,
          fontWeight: 700,
          textAlign: 'center'
        }
      },
      {
        type: 'text',
        left: 'center',
        top: '58%',
        style: {
          text: '涨跌比',
          fill: '#8B949E',
          fontSize: 12,
          fontWeight: 500,
          textAlign: 'center'
        }
      }
    ],
    series: [
      {
        type: 'pie',
        radius: ['60%', '75%'],
        center: ['50%', '50%'],
        silent: false,
        clockwise: true,
        label: {
          show: false
        },
        labelLine: {
          show: false
        },
        emphasis: {
          scale: true,
          scaleSize: 6,
          itemStyle: {
            shadowBlur: 20,
            shadowColor: 'rgba(15, 23, 42, 0.38)'
          }
        },
        data: chartData.length
          ? chartData
          : [
            {
              value: safeTotal || 1,
              name: '暂无数据',
              itemStyle: {
                color: '#334155',
                borderRadius: 4,
                borderColor: '#000',
                borderWidth: 2
              }
            }
          ]
      }
    ]
  };
};

const initThermometerChart = async (): Promise<void> => {
  await nextTick();
  const chartDom = thermometerChartRef.value;
  if (!chartDom) return;
  if (!chartDom.offsetWidth || !chartDom.offsetHeight) return;
  if (thermometerChartInstance.value) {
    thermometerChartInstance.value.dispose();
    thermometerChartInstance.value = null;
  }
  thermometerChartInstance.value = echarts.init(chartDom);
  if (!thermometer.value) {
    thermometerChartInstance.value.clear();
    return;
  }
  setChartOptionSafely(
    thermometerChartInstance.value,
    buildThermometerChartOption(thermometer.value, advanceDeclineRatioText.value)
  );
};

const resizeThermometerChart = (): void => {
  if (thermometerChartInstance.value) {
    thermometerChartInstance.value.resize();
  }
};

const disposeThermometerChart = (): void => {
  if (thermometerChartInstance.value) {
    thermometerChartInstance.value.dispose();
    thermometerChartInstance.value = null;
  }
};

const buildTrendChartOption = (
  series: IndexSeriesPoint[]
): echarts.EChartsOption => {
  if (!Array.isArray(series) || series.length === 0) {
    return {
      tooltip: {
        trigger: 'axis'
      },
      legend: {
        data: ['上证指数', '沪深 300'],
        textStyle: {
          color: '#cbd5f5'
        }
      },
      grid: {
        left: 28,
        right: 18,
        top: 28,
        bottom: 20
      },
      xAxis: {
        type: 'category',
        boundaryGap: false,
        data: [],
        axisLine: {
          lineStyle: {
            color: '#A0B4D8'
          }
        },
        axisLabel: {
          color: '#AFC2E7',
          fontSize: 13,
          margin: 12,
          hideOverlap: true
        }
      },
      yAxis: {
        type: 'value',
        scale: true,
        axisLine: {
          show: false
        },
        axisLabel: {
          color: '#AFC2E7',
          fontSize: 13,
          formatter: (value: number) => value.toLocaleString('zh-CN')
        },
        splitLine: {
          lineStyle: {
            color: '#E1E6F6',
            type: 'dashed'
          }
        }
      },
      series: [
        {
          name: '上证指数',
          type: 'line',
          smooth: true,
          showSymbol: false,
          data: []
        },
        {
          name: '沪深 300',
          type: 'line',
          smooth: true,
          showSymbol: false,
          data: []
        }
      ],
      graphic: {
        type: 'text',
        left: 'center',
        top: 'middle',
        style: {
          text: '暂无走势数据',
          fill: '#8C9BC5',
          fontSize: 14
        }
      }
    };
  }

  return {
    tooltip: {
      trigger: 'axis'
    },
    legend: {
      data: ['上证指数', '沪深 300'],
      textStyle: {
        color: '#cbd5f5'
      }
    },
    grid: {
      left: 28,
      right: 18,
      top: 28,
      bottom: 20
    },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: series.map((p) => p.date),
      axisLine: {
        lineStyle: {
          color: '#A0B4D8'
        }
      },
      axisLabel: {
        color: '#AFC2E7',
        fontSize: 13,
        margin: 12,
        hideOverlap: true
      }
    },
    yAxis: {
      type: 'value',
      scale: true,
      axisLine: {
        show: false
      },
      axisLabel: {
        color: '#AFC2E7',
        fontSize: 13,
        formatter: (value: number) => value.toLocaleString('zh-CN')
      },
      splitLine: {
        lineStyle: {
          color: '#E1E6F6',
          type: 'dashed'
        }
      }
    },
    series: [
      {
        name: '上证指数',
        type: 'line',
        smooth: true,
        showSymbol: false,
        data: series.map((p) => p.shClose),
        lineStyle: {
          width: 2,
          color: '#22c55e'
        },
        areaStyle: {
          color: new (echarts as any).graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(34,197,94,0.3)' },
            { offset: 1, color: 'rgba(15,23,42,0.01)' }
          ])
        }
      },
      {
        name: '沪深 300',
        type: 'line',
        smooth: true,
        showSymbol: false,
        data: series.map((p) => p.hs300Close),
        lineStyle: {
          width: 2,
          color: '#3b82f6'
        },
        areaStyle: {
          color: new (echarts as any).graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(59,130,246,0.3)' },
            { offset: 1, color: 'rgba(15,23,42,0.01)' }
          ])
        }
      }
    ]
  };
};

const initTrendChart = () => {
  if (!trendChartRef.value) return;
  trendChartInstance.value = echarts.init(trendChartRef.value);
  setChartOptionSafely(trendChartInstance.value, buildTrendChartOption(indexSeries.value));
  window.addEventListener('resize', resizeTrendChart);
};

const resizeTrendChart = () => {
  if (trendChartInstance.value) {
    trendChartInstance.value.resize();
  }
};

const disposeTrendChart = () => {
  window.removeEventListener('resize', resizeTrendChart);
  if (trendChartInstance.value) {
    trendChartInstance.value.dispose();
    trendChartInstance.value = null;
  }
};

const setChartOptionSafely = (
  chart: echarts.ECharts | null,
  option: echarts.EChartsOption
): void => {
  if (!chart) {
    return;
  }

  const optionSeries = (option as { series?: unknown }).series;
  const seriesList = Array.isArray(optionSeries) ? optionSeries : [];

  if (!seriesList.length) {
    chart.clear();
    return;
  }

  const hasInvalidSeries = seriesList.some((item) => {
    if (!item || typeof item !== 'object') {
      return true;
    }

    const currentSeries = item as { type?: unknown };
    return typeof currentSeries.type !== 'string' || currentSeries.type.trim() === '';
  });

  if (hasInvalidSeries) {
    chart.clear();
    return;
  }

  try {
    chart.setOption(option, true);
  } catch (error) {
    console.warn('ECharts option invalid, chart cleared safely', error);
    chart.clear();
  }
};

const syncThermometerChart = async (): Promise<void> => {
  await nextTick();
  const chart = thermometerChartInstance.value;
  const chartDom = thermometerChartRef.value;

  if (!chartDom) return;

  if (!thermometer.value) {
    if (chart) {
      chart.clear();
    }
    return;
  }

  if (!chart) {
    await initThermometerChart();
    return;
  }

  setChartOptionSafely(
    chart,
    buildThermometerChartOption(thermometer.value, advanceDeclineRatioText.value)
  );
};

const applyTrendFallback = (): void => {
  indexSeries.value = Array.isArray(indexSeries.value) ? indexSeries.value : [];
};

const applyOverviewFallback = (): void => {
  marketCards.value = Array.isArray(marketCards.value) ? marketCards.value : [];
};

const applyTemperatureFallback = (): void => {
  if (thermometer.value) {
    thermometer.value = {
      ...thermometer.value,
      dataSource: 'fallback'
    };
    return;
  }

  thermometer.value = createMockThermometer();
};

const applySectorFlowsFallback = (): void => {
  sectorFlows.value = createMockSectorFlows();
};

const applyHotConceptsFallback = (): void => {
  hotConcepts.value = createMockHotConcepts();
};

const applyMarketAnalysisFallback = (): void => {
  marketAnalysis.value = lastSuccessfulMarketAnalysis.value ?? createFallbackMarketAnalysis();
};

const fetchIndexTrend = async (): Promise<void> => {
  indexTrendLoading.value = true;

  try {
    indexSeries.value = await requestMarketTrend();
    updateMarketTimestamp();
  } catch (error) {
    console.warn('指数走势获取失败，已保留上次可用数据', error);
    applyTrendFallback();
  } finally {
    indexTrendLoading.value = false;
  }
};

const fetchMarketOverview = async (): Promise<void> => {
  marketOverviewLoading.value = true;

  try {
    const overviewItems = await requestMarketOverview();
    marketCards.value = buildIndexSnapshotsFromApi(overviewItems);
    updateMarketTimestamp();
  } catch (error) {
    console.warn('市场数据获取失败，已自动降级为空安全状态', error);
    applyOverviewFallback();
  } finally {
    marketOverviewLoading.value = false;
  }
};

const fetchMarketTemperature = async (): Promise<void> => {
  marketTemperatureLoading.value = true;

  try {
    const temperatureData = await requestMarketTemperature();
    thermometer.value = mapTemperatureApiToView(temperatureData);
    updateMarketTimestamp();
  } catch (error) {
    console.warn('Market temperature request failed, fallback to last successful thermometer or safe mock', error);
    applyTemperatureFallback();
  } finally {
    marketTemperatureLoading.value = false;
  }
};

const fetchSectorFlows = async (): Promise<void> => {
  sectorFlowsLoading.value = true;

  try {
    sectorFlows.value = await requestSectorFlows();
    updateMarketTimestamp();
  } catch (error) {
    console.warn('Sector flows request failed, keep last successful data', error);
    sectorFlows.value = Array.isArray(sectorFlows.value) ? [...sectorFlows.value] : [];
  } finally {
    sectorFlowsLoading.value = false;
  }
};

const fetchHotConcepts = async (): Promise<void> => {
  hotConceptsLoading.value = true;

  try {
    hotConcepts.value = await requestHotConcepts();
    updateMarketTimestamp();
  } catch (error) {
    console.warn('Hot concepts request failed, keep last successful data', error);
    hotConcepts.value = Array.isArray(hotConcepts.value) ? [...hotConcepts.value] : [];
  } finally {
    hotConceptsLoading.value = false;
  }
};

const fetchSnapshotAnalysis = async (): Promise<void> => {
  marketAnalysisLoading.value = true;

  try {
    const analysis = await requestMarketAnalysis();
    marketAnalysis.value = analysis;
    lastSuccessfulMarketAnalysis.value = analysis;
    updateMarketTimestamp();
  } catch (error) {
    const message = error instanceof Error ? error.message : '市场快照获取失败';
    if (lastSuccessfulMarketAnalysis.value) {
      marketAnalysis.value = lastSuccessfulMarketAnalysis.value;
    } else {
      applyMarketAnalysisFallback();
    }
    console.warn(`${message}，已展示安全兜底快照`, error);
  } finally {
    marketAnalysisLoading.value = false;
  }
};

const fetchAllMarketModules = async (): Promise<void> => {
  marketModulesReady.value = false;
  await Promise.allSettled([
    fetchIndexTrend(),
    fetchMarketOverview(),
    fetchMarketTemperature(),
    fetchSectorFlows(),
    fetchHotConcepts(),
    fetchSnapshotAnalysis()
  ]);
  marketModulesReady.value = true;
};

const handleRefreshAll = (): void => {
  void fetchAllMarketModules();
};

watch(
  () => marketRecapText.value,
  (value) => {
    startMarketRecapTyping(value);
  },
  { immediate: true }
);

watch(
  () => indexSeries.value,
  (val) => {
    if (trendChartInstance.value) {
      setChartOptionSafely(
        trendChartInstance.value,
        buildTrendChartOption(val)
      );
    }
  },
  { deep: true }
);

watch(
  () => thermometer.value,
  () => {
    void syncThermometerChart();
  },
  { deep: true }
);

watch(
  () => advanceDeclineRatioText.value,
  () => {
    void syncThermometerChart();
  }
);

watch(
  () => sectorFlows.value,
  () => {
    void syncSectorFlowChart();
  },
  { deep: true }
);

onMounted(() => {
  initTrendChart();
  void initThermometerChart();
  void initSectorFlowChart().then(() => {
    initSectorFlowResizeObserver();
    resizeSectorFlowChart();
  });
  window.addEventListener('resize', resizeThermometerChart);
  window.addEventListener('resize', resizeSectorFlowChart);
  void fetchAllMarketModules();
});

onBeforeUnmount(() => {
  stopMarketRecapTyping();
  disposeTrendChart();
  window.removeEventListener('resize', resizeThermometerChart);
  window.removeEventListener('resize', resizeSectorFlowChart);
  disposeThermometerChart();
  disposeSectorFlowChart();
});
</script>

<style scoped>
.market-page {
  min-height: 100vh;
  background:
    radial-gradient(circle at top left, rgba(37, 99, 235, 0.1), transparent 22%),
    radial-gradient(circle at 85% 18%, rgba(34, 197, 94, 0.08), transparent 18%),
    #020617;
  color: #e5edff;
}

.market-main {
  padding: 10px 24px 16px;
  display: flex;
  flex-direction: column;
  gap: 8px;
  box-sizing: border-box;
}

.market-command-strip {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 10px;
  margin-top: 2px;
}

.command-item {
  position: relative;
  min-width: 0;
  padding: 12px 14px;
  border-radius: 12px;
  background: linear-gradient(135deg, rgba(9, 14, 28, 0.94), rgba(13, 22, 40, 0.86));
  border: 1px solid rgba(71, 85, 105, 0.48);
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.03), 0 10px 24px rgba(2, 6, 23, 0.28);
  display: flex;
  flex-direction: column;
  gap: 4px;
  overflow: hidden;
}

.command-item::before {
  content: '';
  position: absolute;
  left: 0;
  top: 0;
  bottom: 0;
  width: 2px;
  background: linear-gradient(180deg, rgba(34, 197, 94, 0.95), rgba(59, 130, 246, 0.55));
}

.command-label {
  font-size: 10px;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: #7dd3fc;
}

.command-value {
  color: #f8fafc;
  font-size: 16px;
  font-weight: 700;
  line-height: 1.2;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.command-meta {
  color: #94a3b8;
  font-size: 11px;
  font-family: 'Consolas', 'SFMono-Regular', 'Liberation Mono', monospace;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.market-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 14px;
}

.market-header-text {
  max-width: 60%;
}

.title-row {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 6px;
}

.pill-badge {
  padding: 3px 10px;
  border-radius: 999px;
  font-size: 11px;
  background: linear-gradient(135deg, #22c55e, #4ade80);
  color: #022c22;
  font-weight: 600;
}

.page-title {
  margin: 0;
  font-size: 20px;
  font-weight: 600;
  letter-spacing: 0.04em;
}

.page-subtitle {
  margin: 0;
  margin-top: 4px;
  font-size: 12px;
  color: #9ca3af;
  line-height: 1.7;
}

.market-header-actions {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 12px;
  color: #9ca3af;
}

.timestamp-value {
  color: #e5edff;
}

.top-row,
.bottom-row {
  margin-top: 4px;
}

.bottom-row-balanced {
  margin-top: 2px;
}

.card {
  border-radius: 14px;
  background: radial-gradient(circle at top left, rgba(37, 99, 235, 0.18), transparent 50%),
    rgba(15, 23, 42, 0.96);
  border: 1px solid rgba(148, 163, 184, 0.28);
  color: #e5edff;
  box-shadow: 0 14px 32px rgba(15, 23, 42, 0.75);
}

.card :deep(.el-card__header) {
  padding: 11px 14px;
  border-bottom: 1px solid rgba(51, 65, 85, 0.8);
  background: linear-gradient(
    90deg,
    rgba(15, 23, 42, 0.96),
    rgba(15, 23, 42, 0.75)
  );
}

.card :deep(.el-card__body) {
  padding: 12px 14px 14px;
}

.compact-card :deep(.el-card__body) {
  padding-top: 10px;
  padding-bottom: 12px;
}

.terminal-card :deep(.el-card__header) {
  border-bottom-color: rgba(34, 197, 94, 0.16);
}

.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.card-header-main {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.card-header-sub {
  font-size: 11px;
  color: #9ca3af;
}

.index-trend-body {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.index-chart {
  width: 100%;
  height: 292px;
}

.index-quick-stats {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 10px;
}

.index-stat-item {
  min-width: 0;
  padding: 10px 12px;
  border-radius: 10px;
  background: linear-gradient(180deg, rgba(15, 23, 42, 0.94), rgba(10, 18, 34, 0.96));
  border: 1px solid rgba(71, 85, 105, 0.6);
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.03);
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.index-name-row {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 8px;
  font-size: 12px;
  margin-bottom: 2px;
  min-width: 0;
  white-space: nowrap;
}

.index-name {
  font-weight: 500;
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
}

.index-code {
  color: #9ca3af;
  white-space: nowrap;
  flex-shrink: 0;
}

.index-value-row {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 2px;
  min-width: 0;
  white-space: nowrap;
}

.index-last {
  font-size: clamp(17px, 1.35vw, 20px);
  font-weight: 600;
  line-height: 1.15;
  min-width: 0;
}

.index-change {
  font-size: 11px;
  padding: 2px 8px;
  border-radius: 999px;
  border: 1px solid transparent;
  white-space: nowrap;
  flex-shrink: 0;
}

.index-change.positive {
  background: rgba(220, 38, 38, 0.12);
  border-color: rgba(220, 38, 38, 0.6);
  color: #fecaca;
}

.index-change.negative {
  background: rgba(22, 163, 74, 0.12);
  border-color: rgba(22, 163, 74, 0.6);
  color: #bbf7d0;
}

.index-change.neutral {
  background: rgba(148, 163, 184, 0.12);
  border-color: rgba(148, 163, 184, 0.6);
  color: #e5e7eb;
}

.change-amount {
  margin-left: 4px;
  opacity: 0.9;
}

.index-extra-row {
  display: flex;
  justify-content: space-between;
  gap: 8px;
  font-size: 10px;
  color: #9ca3af;
  white-space: nowrap;
}

.index-extra-row > span {
  flex: 1;
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
}

.index-extra-row > span:nth-child(2) {
  text-align: center;
}

.index-extra-row > span:nth-child(3) {
  text-align: right;
}

@media (max-width: 1400px) {
  .index-quick-stats {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

.thermometer-card {
  height: 100%;
}

.thermometer-card :deep(.el-card__body) {
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  min-height: 0;
}

.thermometer-body {
  display: flex;
  flex-direction: column;
  gap: 10px;
  flex: 1;
}

.thermometer-main {
  display: flex;
  gap: 12px;
}

.thermometer-chart-shell {
  width: 152px;
  height: 152px;
  border-radius: 24px;
  background:
    radial-gradient(circle at 50% 42%, rgba(246, 70, 93, 0.08), transparent 44%),
    radial-gradient(circle at 60% 68%, rgba(46, 189, 133, 0.08), transparent 48%),
    rgba(6, 12, 24, 0.94);
  border: 1px solid rgba(148, 163, 184, 0.14);
  box-shadow:
    inset 0 0 0 1px rgba(255, 255, 255, 0.02),
    0 18px 28px rgba(2, 6, 23, 0.42);
  display: flex;
  align-items: center;
  justify-content: center;
}

.thermometer-chart {
  width: 100%;
  height: 100%;
}

.thermometer-metrics {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 8px;
  font-size: 12px;
  padding-top: 2px;
}

.metric-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.metric-label {
  color: #9ca3af;
}

.metric-value {
  font-weight: 500;
}

.metric-value.positive {
  color: #bbf7d0;
}

.metric-value.negative {
  color: #fecaca;
}

.metric-value.neutral {
  color: #e5e7eb;
}

.thermometer-comment {
  margin-top: 4px;
  font-size: 12px;
  color: #d1d5db;
  line-height: 1.7;
}

.bottom-left-col,
.bottom-right-col {
  min-height: 0;
}

.bottom-left-col {
  display: flex;
  flex-direction: column;
  height: 100%;
}

.sector-flow-card {
  flex: 1;
  display: flex;
  flex-direction: column;
}

.sector-flow-card :deep(.el-card__body) {
  display: flex;
  flex: 1;
  flex-direction: column;
  min-height: 0;
}

.sector-flow-body {
  min-height: 0;
  display: flex;
  flex: 1;
  flex-direction: column;
}

.sector-flow-chart {
  width: 100%;
  flex: 1;
  height: 100% !important;
  min-height: 404px;
}

.bottom-right-col {
  display: flex;
  flex-direction: column;
  height: 100%;
}

.right-stack {
  display: flex;
  flex-direction: column;
  gap: 10px;
  height: 100%;
  flex: 1;
}

.hot-concepts-card {
  margin: 0;
}

.hot-concepts-card :deep(.el-card__body) {
  padding-top: 10px;
}

.snapshot-card {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-height: 0;
}

.snapshot-card :deep(.el-card__body) {
  display: flex;
  flex: 1;
  flex-direction: column;
  min-height: 0;
}

.hot-concepts-body {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
}

.hot-concept-badge {
  width: 100%;
  min-height: 66px;
  padding: 12px 14px;
  border-radius: 12px;
  background: linear-gradient(135deg, rgba(15, 23, 42, 0.92), rgba(8, 15, 28, 0.72));
  border: 1px solid rgba(148, 163, 184, 0.12);
  box-shadow: inset 0 0 18px rgba(59, 130, 246, 0.06), 0 10px 24px rgba(2, 6, 23, 0.36);
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  gap: 6px;
  position: relative;
  overflow: hidden;
}

.hot-concept-badge::after {
  content: '';
  position: absolute;
  inset: 0;
  background: linear-gradient(120deg, transparent, rgba(255, 255, 255, 0.06), transparent);
  transform: translateX(-100%);
  animation: badgeSweep 3.4s linear infinite;
}

.hot-concept-badge.is-up {
  border-color: rgba(246, 70, 93, 0.2);
}

.hot-concept-badge.is-down {
  border-color: rgba(46, 189, 133, 0.2);
}

.hot-concept-name {
  font-size: 13px;
  font-weight: 800;
  color: #e5edff;
  letter-spacing: 0.04em;
}

.hot-concept-rate {
  font-size: 13px;
  font-weight: 800;
  font-family: 'Consolas', 'SFMono-Regular', 'Liberation Mono', monospace;
}

.hot-concept-badge.is-up .hot-concept-rate {
  color: #fda4af;
}

.hot-concept-badge.is-down .hot-concept-rate {
  color: #86efac;
}

.snapshot-body {
  min-height: 0;
  padding: 2px 0 0;
  display: flex;
  flex: 1;
  flex-direction: column;
}

.snapshot-terminal {
  min-height: 0;
  border-radius: 16px;
  overflow: hidden;
  background: linear-gradient(180deg, rgba(2, 6, 23, 0.98), rgba(3, 7, 18, 0.96));
  border: 1px solid rgba(148, 163, 184, 0.16);
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.04), 0 18px 40px rgba(2, 6, 23, 0.5);
  display: flex;
  flex: 1;
  flex-direction: column;
}

.snapshot-terminal-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 12px 16px;
  background: linear-gradient(90deg, rgba(7, 16, 25, 0.98), rgba(11, 28, 25, 0.92));
  border-bottom: 1px solid rgba(34, 197, 94, 0.14);
  backdrop-filter: blur(10px);
}

.snapshot-terminal-status {
  display: flex;
  align-items: center;
  gap: 8px;
}

.snapshot-terminal-dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: #22c55e;
  box-shadow: 0 0 0 0 rgba(34, 197, 94, 0.7);
  animation: terminalPulse 1.8s infinite;
}

.snapshot-terminal-label {
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 0.06em;
  color: #bbf7d0;
  text-transform: uppercase;
}

.snapshot-generated-at {
  font-size: 11px;
  color: #cbd5e1;
  font-family: 'Consolas', 'SFMono-Regular', 'Liberation Mono', monospace;
}

.snapshot-terminal-screen {
  min-height: 0;
  padding: 20px 20px 22px;
  background: radial-gradient(circle at top left, rgba(34, 197, 94, 0.1), transparent 26%), linear-gradient(180deg, rgba(2, 10, 15, 0.96), rgba(2, 6, 23, 0.98));
  display: flex;
  flex: 1;
  flex-direction: column;
}

.snapshot-terminal-intro {
  margin-bottom: 10px;
  font-size: 10px;
  letter-spacing: 0.14em;
  color: #64748b;
  font-family: 'Consolas', 'SFMono-Regular', 'Liberation Mono', monospace;
}

.snapshot-terminal-report {
  display: flex;
  flex-direction: column;
  gap: 12px;
  line-height: 1.85;
  color: #f8fafc;
  font-size: 13px;
  font-family: 'Consolas', 'SFMono-Regular', 'Liberation Mono', monospace;
  flex: 1;
  border-top: 1px dashed rgba(71, 85, 105, 0.38);
  padding-top: 12px;
}

.snapshot-terminal-line {
  display: grid;
  grid-template-columns: auto 1fr;
  align-items: flex-start;
  gap: 10px;
}

.snapshot-terminal-copy {
  flex: 1;
  min-height: 28px;
  color: #f8fafc;
  white-space: pre-wrap;
}

:deep(.ai-badge) {
  display: inline-block;
  background: linear-gradient(90deg, rgba(46, 189, 133, 0.15) 0%, transparent 100%);
  color: #2EBD85;
  border-left: 2px solid #2EBD85;
  padding: 2px 8px;
  margin-right: 8px;
  font-weight: 600;
  font-size: 13px;
  letter-spacing: 1px;
}

:deep(.el-loading-spinner .path) {
  stroke: #2EBD85;
}

:deep(.el-loading-spinner .el-loading-text) {
  color: #2EBD85;
  letter-spacing: 1px;
}

.snapshot-terminal-cursor {
  display: inline-block;
  width: 8px;
  height: 16px;
  margin-left: 4px;
  transform: translateY(2px);
  background: #86efac;
  animation: terminalCursorBlink 1s steps(1) infinite;
}

.snapshot-empty-state {
  min-height: 0;
  display: flex;
  flex: 1;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 8px;
  text-align: center;
  color: #94a3b8;
}

@media (max-width: 1200px) {
  .market-main {
    padding: 12px 18px 18px;
  }

  .market-command-strip {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .market-header {
    flex-direction: column;
    align-items: stretch;
  }

  .market-header-text {
    max-width: 100%;
  }

  .market-header-actions {
    justify-content: space-between;
  }

  .thermometer-main {
    flex-direction: column;
    align-items: center;
  }

  .thermometer-metrics {
    width: 100%;
    padding-top: 0;
  }
}

@media (max-width: 992px) {
  .top-row,
  .bottom-row {
    margin-top: 8px;
  }

  .market-command-strip {
    grid-template-columns: 1fr;
  }

  .index-chart {
    height: 248px;
  }

  .sector-flow-chart {
    min-height: 340px;
  }
}

@media (max-width: 768px) {
  .market-main {
    padding: 12px 14px 18px;
  }

  .index-quick-stats,
  .hot-concepts-body {
    grid-template-columns: 1fr;
  }

  .snapshot-terminal-bar {
    flex-direction: column;
    align-items: flex-start;
  }
}

.snapshot-empty-title {
  font-size: 14px;
  font-weight: 600;
  color: #e2e8f0;
}

.snapshot-empty-desc {
  font-size: 12px;
  line-height: 1.7;
}

@keyframes terminalPulse {
  0% {
    box-shadow: 0 0 0 0 rgba(34, 197, 94, 0.65);
    opacity: 0.95;
  }
  70% {
    box-shadow: 0 0 0 9px rgba(34, 197, 94, 0);
    opacity: 1;
  }
  100% {
    box-shadow: 0 0 0 0 rgba(34, 197, 94, 0);
    opacity: 0.9;
  }
}

@keyframes terminalCursorBlink {
  0%,
  49% {
    opacity: 1;
  }
  50%,
  100% {
    opacity: 0;
  }
}

@keyframes badgeSweep {
  0% {
    transform: translateX(-120%);
  }
  100% {
    transform: translateX(140%);
  }
}
</style>



.thermometer-source-chip {
  display: inline-flex;
  align-items: center;
  padding: 1px 8px;
  border-radius: 999px;
  font-size: 10px;
  line-height: 1.6;
  font-weight: 500;
  letter-spacing: 0.02em;
  border: 1px solid transparent;
  opacity: 0.82;
}

.thermometer-source-chip.is-real {
  color: rgba(134, 239, 172, 0.95);
  background: rgba(34, 197, 94, 0.1);
  border-color: rgba(34, 197, 94, 0.22);
}

.thermometer-source-chip.is-fallback {
  color: rgba(251, 191, 36, 0.94);
  background: rgba(245, 158, 11, 0.1);
  border-color: rgba(245, 158, 11, 0.22);
}
