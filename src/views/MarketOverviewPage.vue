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
            class="card thermometer-card"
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

              <div class="thermometer-comment">
                {{ thermometer.comment }}
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>

      <!-- 下半区：行业资金流向 + 市场快照 -->
      <el-row :gutter="14" class="bottom-row">
        <el-col :span="15">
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

        <el-col :span="9">
          <el-card class="card snapshot-card" shadow="hover">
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
  fetchMarketAnalysis as requestMarketAnalysis,
  fetchMarketOverview as requestMarketOverview,
  fetchMarketTemperature as requestMarketTemperature,
  fetchMarketTrend as requestMarketTrend,
  fetchSectorFlows as requestSectorFlows,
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

const indexSeries = ref<IndexSeriesPoint[]>([]);
const marketCards = ref<IndexSnapshot[]>([]);
const thermometer = ref<MarketThermometer | null>(null);
const sectorFlows = ref<SectorFlow[]>([]);
const marketAnalysis = ref<MarketAnalysis | null>(null);
const lastSuccessfulMarketAnalysis = ref<MarketAnalysis | null>(null);
const marketOverviewLoading = ref(false);
const indexTrendLoading = ref(false);
const marketTemperatureLoading = ref(false);
const sectorFlowsLoading = ref(false);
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

    return {
      code: codeMap[item.name] || item.name,
      name: item.name,
      last: Number(safeLatest.toFixed(2)),
      changePercent: Number(safeChangePercent.toFixed(6)),
      changeAmount: Number(safeChangeAmount.toFixed(2)),
      high: Number((safeLatest * 1.008).toFixed(2)),
      low: Number((safeLatest * 0.992).toFixed(2)),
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
    comment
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
    comment
  };
};

const createMockSectorFlows = (): SectorFlow[] => {
  const baseSectors: SectorFlow[] = [
    {
      name: '半导体与芯片设计',
      netInflow: 120e8,
      direction: 'in',
      intensity: 'strong'
    },
    {
      name: '医药生物与创新药',
      netInflow: 58e8,
      direction: 'in',
      intensity: 'medium'
    },
    {
      name: '高股息红利（电力/公用事业）',
      netInflow: 32e8,
      direction: 'in',
      intensity: 'weak'
    },
    {
      name: '券商与资本市场',
      netInflow: -45e8,
      direction: 'out',
      intensity: 'medium'
    },
    {
      name: '可选消费（家电/汽车）',
      netInflow: -26e8,
      direction: 'out',
      intensity: 'weak'
    }
  ];

  return baseSectors.map((s) => {
    const noise = (Math.random() - 0.5) * Math.abs(s.netInflow) * 0.2;
    const net = s.netInflow + noise;
    return {
      ...s,
      netInflow: Math.round(net)
    };
  });
};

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

const buildSectorFlowChartOption = (
  data: SectorFlow[]
): echarts.EChartsOption => {
  const categories = data.map((item) => item.name);
  const valuesInYi = data.map((item) => Number((item.netInflow / 1e8).toFixed(2)));

  return {
    backgroundColor: 'transparent',
    animationDuration: 700,
    animationEasing: 'cubicOut',
    grid: {
      left: 18,
      right: 76,
      top: 10,
      bottom: 4,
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
      data: categories,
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
        color: '#C6D0E1',
        fontSize: 13,
        fontWeight: 600,
        margin: 16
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
        barWidth: 16,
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
                    { offset: 0, color: 'rgba(246, 70, 93, 0.2)' },
                    { offset: 1, color: '#F6465D' }
                  ]
                : [
                    { offset: 0, color: 'rgba(46, 189, 133, 0.2)' },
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
  sectorFlowChartInstance.value.setOption(buildSectorFlowChartOption(sectorFlows.value), true);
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

  chart.setOption(buildSectorFlowChartOption(sectorFlows.value), true);
};

const resizeSectorFlowChart = (): void => {
  if (sectorFlowChartInstance.value) {
    sectorFlowChartInstance.value.resize();
  }
};

const disposeSectorFlowChart = (): void => {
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
  thermometerChartInstance.value.setOption(
    buildThermometerChartOption(thermometer.value, advanceDeclineRatioText.value),
    true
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
        left: 34,
        right: 16,
        top: 36,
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
          color: '#8C9BC5',
          fontSize: 12
        }
      },
      yAxis: {
        type: 'value',
        scale: true,
        axisLine: {
          show: false
        },
        axisLabel: {
          color: '#8C9BC5',
          fontSize: 12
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
      left: 34,
      right: 16,
      top: 36,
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
        color: '#8C9BC5',
        fontSize: 12
      }
    },
    yAxis: {
      type: 'value',
      scale: true,
      axisLine: {
        show: false
      },
      axisLabel: {
        color: '#8C9BC5',
        fontSize: 12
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
  trendChartInstance.value.setOption(buildTrendChartOption(indexSeries.value));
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

  chart.setOption(
    buildThermometerChartOption(thermometer.value, advanceDeclineRatioText.value),
    true
  );
};

const applyTrendFallback = (): void => {
  indexSeries.value = Array.isArray(indexSeries.value) ? indexSeries.value : [];
};

const applyOverviewFallback = (): void => {
  marketCards.value = Array.isArray(marketCards.value) ? marketCards.value : [];
};

const applyTemperatureFallback = (): void => {
  thermometer.value = createMockThermometer();
};

const applySectorFlowsFallback = (): void => {
  sectorFlows.value = createMockSectorFlows();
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
    console.warn('市场温度计获取失败，已自动降级为保护性兜底', error);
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
    console.warn('行业资金流获取失败，已自动降级为保护性兜底', error);
    applySectorFlowsFallback();
  } finally {
    sectorFlowsLoading.value = false;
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
      trendChartInstance.value.setOption(
        buildTrendChartOption(val),
        true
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
  void initSectorFlowChart();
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
  background: radial-gradient(circle at top left, #020617 0, #020617 40%, #020617 100%);
  color: #e5edff;
}

.market-main {
  padding: 14px 28px 20px;
  display: flex;
  flex-direction: column;
  gap: 10px;
  box-sizing: border-box;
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
  margin-top: 6px;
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
  height: 272px;
}

.index-quick-stats {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 10px;
}

.index-stat-item {
  min-width: 0;
  padding: 8px 10px;
  border-radius: 10px;
  background: rgba(15, 23, 42, 0.9);
  border: 1px solid rgba(55, 65, 81, 0.8);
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

.thermometer-body {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.thermometer-main {
  display: flex;
  gap: 12px;
}

.thermometer-chart-shell {
  width: 146px;
  height: 146px;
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
  padding-top: 6px;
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

.sector-flow-body {
  min-height: 248px;
}

.sector-flow-chart {
  width: 100%;
  height: 248px;
}

.snapshot-body {
  min-height: 248px;
  padding: 2px 0 0;
}

.snapshot-terminal {
  min-height: 248px;
  border-radius: 16px;
  overflow: hidden;
  background: linear-gradient(180deg, rgba(2, 6, 23, 0.98), rgba(3, 7, 18, 0.96));
  border: 1px solid rgba(148, 163, 184, 0.16);
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.04), 0 18px 40px rgba(2, 6, 23, 0.5);
}

.snapshot-terminal-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 12px 16px;
  background: linear-gradient(90deg, rgba(8, 15, 28, 0.95), rgba(12, 23, 38, 0.9));
  border-bottom: 1px solid rgba(148, 163, 184, 0.14);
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
  min-height: 196px;
  padding: 24px;
  background: radial-gradient(circle at top left, rgba(34, 197, 94, 0.08), transparent 28%), linear-gradient(180deg, rgba(3, 7, 18, 0.94), rgba(2, 6, 23, 0.98));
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
  gap: 14px;
  line-height: 2;
  color: #f8fafc;
  font-size: 14px;
  font-family: 'Consolas', 'SFMono-Regular', 'Liberation Mono', monospace;
}

.snapshot-terminal-line {
  display: flex;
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
  min-height: 220px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 8px;
  text-align: center;
  color: #94a3b8;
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
</style>


