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
            @click="handleRefreshAll"
          >
            刷新今日概况（Mock）
          </el-button>
          <span class="timestamp">
            数据时间：
            <span class="timestamp-value">{{ mockTimestamp }}</span>
          </span>
        </div>
      </div>

      <!-- 上半区：指数走势 + 市场温度计 -->
      <el-row :gutter="16" class="top-row">
        <el-col :span="16">
          <el-card class="card index-trend-card" shadow="hover">
            <template #header>
              <div class="card-header">
                <div class="card-header-main">
                  <span>核心指数走势</span>
                  <span class="card-header-sub">
                    上证指数 &nbsp;·&nbsp; 沪深 300 近 3 个月日线表现（Mock）
                  </span>
                </div>
              </div>
            </template>

            <div class="index-trend-body">
              <div
                ref="trendChartRef"
                class="index-chart"
              ></div>

              <div class="index-quick-stats" v-if="indexSnapshots.length">
                <div
                  v-for="snap in indexSnapshots"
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
                      :class="snap.changePercent >= 0 ? 'positive' : 'negative'"
                    >
                      {{ formatPercent(snap.changePercent) }}
                      <span class="change-amount">
                        {{ snap.changeAmount >= 0 ? '+' : '' }}{{ snap.changeAmount.toFixed(2) }}
                      </span>
                    </span>
                  </div>
                  <div class="index-extra-row">
                    <span>高: {{ snap.high.toFixed(2) }}</span>
                    <span>低: {{ snap.low.toFixed(2) }}</span>
                    <span>成交额: {{ formatAmount(snap.amount) }}</span>
                  </div>
                </div>
              </div>
            </div>
          </el-card>
        </el-col>

        <el-col :span="8">
          <el-card class="card thermometer-card" shadow="hover">
            <template #header>
              <div class="card-header">
                <div class="card-header-main">
                  <span>今日市场温度计</span>
                  <span class="card-header-sub">
                    涨跌家数 · 情绪分位 · 风险偏好（Mock）
                  </span>
                </div>
              </div>
            </template>

            <div class="thermometer-body" v-if="thermometer">
              <div class="thermometer-main">
                <div class="thermometer-circle">
                  <div class="thermometer-score">
                    {{ thermometer.heatScore }}
                  </div>
                  <div class="thermometer-label">
                    {{ thermometer.level }}
                  </div>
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

              <div class="thermometer-progress">
                <div class="progress-track">
                  <div
                    class="progress-fill"
                    :style="{ width: `${thermometer.heatScore}%` }"
                  ></div>
                  <div class="progress-scale">
                    <span>冷静</span>
                    <span>中性</span>
                    <span>亢奋</span>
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
      <el-row :gutter="16" class="bottom-row">
        <el-col :span="16">
          <el-card class="card sector-flow-card" shadow="hover">
            <template #header>
              <div class="card-header">
                <div class="card-header-main">
                  <span>行业资金流向</span>
                  <span class="card-header-sub">
                    重点关注资金净流入/流出板块，辅助判断当日主线与轮动（Mock）
                  </span>
                </div>
              </div>
            </template>

            <div class="sector-flow-body">
              <div
                v-for="sector in sectorFlows"
                :key="sector.name"
                class="sector-row"
              >
                <div class="sector-main">
                  <div class="sector-name-row">
                    <span class="sector-name">{{ sector.name }}</span>
                    <span
                      class="sector-direction"
                      :class="sector.direction === 'in' ? 'in' : 'out'"
                    >
                      {{ sector.direction === 'in' ? '资金净流入' : '资金净流出' }}
                    </span>
                  </div>
                  <div class="sector-meta">
                    <span>净流{{ sector.direction === 'in' ? '入' : '出' }}：</span>
                    <span
                      :class="[
                        'sector-amount',
                        sector.direction === 'in' ? 'positive' : 'negative'
                      ]"
                    >
                      {{ formatAmount(sector.netInflow) }}
                    </span>
                  </div>
                </div>
                <div class="sector-intensity">
                  <span
                    class="intensity-pill"
                    :class="`intensity-${sector.intensity}`"
                  >
                    {{ intensityTextMap[sector.intensity] }}
                  </span>
                </div>
              </div>
            </div>
          </el-card>
        </el-col>

        <el-col :span="8">
          <el-card class="card snapshot-card" shadow="hover">
            <template #header>
              <div class="card-header">
                <div class="card-header-main">
                  <span>市场快照</span>
                  <span class="card-header-sub">
                    从指数结构到资金偏好的一屏式鸟瞰（Mock）
                  </span>
                </div>
              </div>
            </template>
            
            <div class="snapshot-body">
              <ul class="snapshot-list">
                <li class="snapshot-item">
                  <span class="snapshot-label">主导指数</span>
                  <span class="snapshot-value">
                    {{ leadingIndexText }}
                  </span>
                </li>
                <li class="snapshot-item">
                  <span class="snapshot-label">情绪分位</span>
                  <span class="snapshot-value">
                    {{ thermometer ? `${thermometer.level} · 约 ${thermometer.heatScore} 分` : '-' }}
                  </span>
                </li>
                <li class="snapshot-item">
                  <span class="snapshot-label">风格偏好</span>
                  <span class="snapshot-value">
                    {{ styleBiasText }}
                  </span>
                </li>
                <li class="snapshot-item">
                  <span class="snapshot-label">短线风险提示</span>
                  <span class="snapshot-value">
                    {{ shortTermRiskHint }}
                  </span>
                </li>
              </ul>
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
  computed,
  onMounted,
  onBeforeUnmount,
  watch
} from 'vue';
import * as echarts from 'echarts';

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

type IntensityLevel = 'strong' | 'medium' | 'weak';

interface SectorFlow {
  name: string;
  netInflow: number;
  direction: 'in' | 'out';
  intensity: IntensityLevel;
}

interface MarketThermometer {
  heatScore: number; // 0-100
  level: string;
  advanceCount: number;
  declineCount: number;
  flatCount: number;
  comment: string;
}

const trendChartRef = ref<HTMLDivElement | null>(null);
const trendChartInstance = ref<echarts.ECharts | null>(null);

const indexSeries = ref<IndexSeriesPoint[]>([]);
const indexSnapshots = ref<IndexSnapshot[]>([]);
const thermometer = ref<MarketThermometer | null>(null);
const sectorFlows = ref<SectorFlow[]>([]);

const mockTimestamp = computed(() => {
  const now = new Date();
  return now.toLocaleString('zh-CN', {
    hour12: false
  });
});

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

const leadingIndexText = computed(() => {
  if (!indexSnapshots.value.length) {
    return '等待 Mock 数据加载';
  }
  const sorted = [...indexSnapshots.value].sort(
    (a, b) => b.changePercent - a.changePercent
  );
  const top = sorted[0];
  return `${top.name} · ${formatPercent(top.changePercent)}`;
});

const styleBiasText = computed(() => {
  if (!sectorFlows.value.length) {
    return '暂未识别明确风格偏好';
  }
  const inFlows = sectorFlows.value.filter(
    (s) => s.direction === 'in'
  );
  if (!inFlows.length) {
    return '资金偏防御，成长风格暂时受压制';
  }
  const topSector = inFlows[0];
  if (topSector.name.includes('科技') || topSector.name.includes('成长')) {
    return '偏向成长与科技赛道，短期高波动但弹性较强';
  }
  if (topSector.name.includes('银行') || topSector.name.includes('红利')) {
    return '资金青睐高股息与稳健资产，偏向防御风格';
  }
  return `资金更关注 ${topSector.name} 方向，整体风格中性略偏进取`;
});

const shortTermRiskHint = computed(() => {
  if (!thermometer.value) return '等待温度计数据加载';
  if (thermometer.value.heatScore >= 75) {
    return '市场情绪偏亢奋，短线追高需警惕回撤风险，可考虑分批减仓或拉长持有周期。';
  }
  if (thermometer.value.heatScore <= 35) {
    return '情绪偏冷，优质资产估值可能更具吸引力，但需防范基本面恶化带来的“价值陷阱”。';
  }
  return '整体情绪中性，结构性机会与局部回调风险并存，适合精选标的、控制仓位。';
});

const formatPercent = (v: number) =>
  `${(v * 100).toFixed(2)}%`;

const formatAmount = (amount: number) => {
  if (amount >= 1e11) {
    return `${(amount / 1e11).toFixed(2)} 万亿`;
  }
  if (amount >= 1e8) {
    return `${(amount / 1e8).toFixed(2)} 亿`;
  }
  if (amount >= 1e4) {
    return `${(amount / 1e4).toFixed(2)} 万`;
  }
  return amount.toFixed(0);
};

const generateMockIndexSeries = (): IndexSeriesPoint[] => {
  const days = 60; // 约 3 个月交易日
  const now = new Date();
  const data: IndexSeriesPoint[] = [];
  let sh = 3200;
  let hs300 = 3900;

  for (let i = days - 1; i >= 0; i--) {
    const d = new Date(now);
    d.setDate(d.getDate() - i);
    // 简单按日推进，忽略节假日
    const driftSh = (Math.random() - 0.48) * 25;
    const driftHs = (Math.random() - 0.5) * 28;
    sh = Math.max(2800, sh + driftSh);
    hs300 = Math.max(3600, hs300 + driftHs);

    const month = (d.getMonth() + 1).toString().padStart(2, '0');
    const day = d.getDate().toString().padStart(2, '0');

    data.push({
      date: `${month}-${day}`,
      shClose: parseFloat(sh.toFixed(2)),
      hs300Close: parseFloat(hs300.toFixed(2))
    });
  }

  return data;
};

const buildIndexSnapshotsFromSeries = (
  series: IndexSeriesPoint[]
): IndexSnapshot[] => {
  if (!series.length) return [];

  const first = series[0];
  const last = series[series.length - 1];

  const shChange = last.shClose - first.shClose;
  const hsChange = last.hs300Close - first.hs300Close;

  const shChangePercent = shChange / first.shClose;
  const hsChangePercent = hsChange / first.hs300Close;

  const shHigh = Math.max(...series.map((p) => p.shClose));
  const shLow = Math.min(...series.map((p) => p.shClose));
  const hsHigh = Math.max(...series.map((p) => p.hs300Close));
  const hsLow = Math.min(...series.map((p) => p.hs300Close));

  return [
    {
      code: '000001.SH',
      name: '上证指数',
      last: last.shClose,
      changePercent: shChangePercent,
      changeAmount: shChange,
      high: shHigh,
      low: shLow,
      amount: 950e8
    },
    {
      code: '000300.SH',
      name: '沪深 300',
      last: last.hs300Close,
      changePercent: hsChangePercent,
      changeAmount: hsChange,
      high: hsHigh,
      low: hsLow,
      amount: 780e8
    }
  ];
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

const buildTrendChartOption = (
  series: IndexSeriesPoint[]
): echarts.EChartsOption => {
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
      left: 40,
      right: 20,
      top: 40,
      bottom: 30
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
        color: '#8C9BC5'
      }
    },
    yAxis: {
      type: 'value',
      axisLine: {
        show: false
      },
      axisLabel: {
        color: '#8C9BC5'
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
  if (indexSeries.value.length) {
    trendChartInstance.value.setOption(
      buildTrendChartOption(indexSeries.value)
    );
  }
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

const refreshMockData = () => {
  indexSeries.value = generateMockIndexSeries();
  indexSnapshots.value = buildIndexSnapshotsFromSeries(
    indexSeries.value
  );
  thermometer.value = createMockThermometer();
  sectorFlows.value = createMockSectorFlows();
};

const handleRefreshAll = () => {
  refreshMockData();
  if (trendChartInstance.value && indexSeries.value.length) {
    trendChartInstance.value.setOption(
      buildTrendChartOption(indexSeries.value),
      true
    );
  }
};

watch(
  () => indexSeries.value,
  (val) => {
    if (trendChartInstance.value && val.length) {
      trendChartInstance.value.setOption(
        buildTrendChartOption(val),
        true
      );
    }
  },
  { deep: true }
);

onMounted(() => {
  refreshMockData();
  initTrendChart();
});

onBeforeUnmount(() => {
  disposeTrendChart();
});
</script>

<style scoped>
.market-page {
  min-height: 100vh;
  background: radial-gradient(circle at top left, #020617 0, #020617 40%, #020617 100%);
  color: #e5edff;
}

.market-main {
  padding: 16px 32px 24px;
  display: flex;
  flex-direction: column;
  gap: 12px;
  box-sizing: border-box;
}

.market-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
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
  margin-top: 8px;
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
  padding: 12px 14px;
  border-bottom: 1px solid rgba(51, 65, 85, 0.8);
  background: linear-gradient(
    90deg,
    rgba(15, 23, 42, 0.96),
    rgba(15, 23, 42, 0.75)
  );
}

.card :deep(.el-card__body) {
  padding: 14px 16px 16px;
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
  gap: 10px;
}

.index-chart {
  width: 100%;
  height: 260px;
}

.index-quick-stats {
  display: flex;
  gap: 12px;
}

.index-stat-item {
  flex: 1;
  padding: 8px 10px;
  border-radius: 10px;
  background: rgba(15, 23, 42, 0.9);
  border: 1px solid rgba(55, 65, 81, 0.8);
}

.index-name-row {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  font-size: 12px;
  margin-bottom: 4px;
}

.index-name {
  font-weight: 500;
}

.index-code {
  color: #9ca3af;
}

.index-value-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 4px;
}

.index-last {
  font-size: 20px;
  font-weight: 600;
}

.index-change {
  font-size: 12px;
  padding: 2px 8px;
  border-radius: 999px;
  border: 1px solid transparent;
}

.index-change.positive {
  background: rgba(22, 163, 74, 0.12);
  border-color: rgba(22, 163, 74, 0.6);
  color: #bbf7d0;
}

.index-change.negative {
  background: rgba(220, 38, 38, 0.12);
  border-color: rgba(220, 38, 38, 0.6);
  color: #fecaca;
}

.change-amount {
  margin-left: 4px;
  opacity: 0.9;
}

.index-extra-row {
  display: flex;
  justify-content: space-between;
  font-size: 11px;
  color: #9ca3af;
}

.thermometer-body {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.thermometer-main {
  display: flex;
  gap: 12px;
}

.thermometer-circle {
  width: 110px;
  height: 110px;
  border-radius: 999px;
  background: conic-gradient(
    from 180deg,
    #22c55e 0,
    #22c55e 30%,
    #a3e635 45%,
    #fbbf24 60%,
    #f97316 75%,
    #ef4444 100%
  );
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
}

.thermometer-circle::after {
  content: '';
  position: absolute;
  inset: 8px;
  border-radius: inherit;
  background: radial-gradient(circle at top, #020617, #020617);
}

.thermometer-score {
  position: relative;
  font-size: 26px;
  font-weight: 700;
}

.thermometer-label {
  position: absolute;
  bottom: 18px;
  left: 0;
  right: 0;
  text-align: center;
  font-size: 12px;
  color: #e5e7eb;
}

.thermometer-metrics {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 4px;
  font-size: 12px;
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

.thermometer-progress {
  padding: 4px 0 0;
}

.progress-track {
  position: relative;
  height: 10px;
  border-radius: 999px;
  background: rgba(15, 23, 42, 0.9);
  border: 1px solid rgba(55, 65, 81, 0.8);
  overflow: hidden;
}

.progress-fill {
  position: absolute;
  inset: 0;
  border-radius: inherit;
  background: linear-gradient(90deg, #22c55e, #f97316, #ef4444);
}

.progress-scale {
  position: absolute;
  left: 0;
  right: 0;
  top: 12px;
  display: flex;
  justify-content: space-between;
  font-size: 10px;
  color: #6b7280;
}

.thermometer-comment {
  margin-top: 4px;
  font-size: 12px;
  color: #d1d5db;
  line-height: 1.7;
}

.sector-flow-body {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.sector-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 6px 8px;
  border-radius: 10px;
  background: rgba(15, 23, 42, 0.9);
  border: 1px solid rgba(31, 41, 55, 0.9);
}

.sector-main {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.sector-name-row {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
}

.sector-name {
  font-weight: 500;
}

.sector-direction {
  padding: 1px 8px;
  border-radius: 999px;
  font-size: 11px;
}

.sector-direction.in {
  background: rgba(22, 163, 74, 0.15);
  color: #bbf7d0;
}

.sector-direction.out {
  background: rgba(220, 38, 38, 0.15);
  color: #fecaca;
}

.sector-meta {
  font-size: 11px;
  color: #9ca3af;
}

.sector-amount {
  margin-left: 2px;
}

.sector-amount.positive {
  color: #bbf7d0;
}

.sector-amount.negative {
  color: #fecaca;
}

.sector-intensity {
  display: flex;
  align-items: center;
}

.intensity-pill {
  padding: 2px 10px;
  border-radius: 999px;
  font-size: 11px;
  border: 1px solid transparent;
}

.intensity-strong {
  background: rgba(37, 99, 235, 0.15);
  border-color: rgba(37, 99, 235, 0.7);
  color: #bfdbfe;
}

.intensity-medium {
  background: rgba(234, 179, 8, 0.12);
  border-color: rgba(234, 179, 8, 0.7);
  color: #fef3c7;
}

.intensity-weak {
  background: rgba(148, 163, 184, 0.1);
  border-color: rgba(148, 163, 184, 0.7);
  color: #e5e7eb;
}

.snapshot-body {
  padding: 4px 2px 0;
}

.snapshot-list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.snapshot-item {
  display: flex;
  justify-content: space-between;
  font-size: 12px;
}

.snapshot-label {
  color: #9ca3af;
}

.snapshot-value {
  max-width: 60%;
  text-align: right;
  color: #e5e7eb;
}
</style>

