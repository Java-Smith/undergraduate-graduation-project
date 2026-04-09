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
      <el-row :gutter="16" class="top-row">
        <el-col :span="16">
          <el-card class="card index-trend-card" shadow="hover" v-loading="marketOverviewLoading">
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

        <el-col :span="8">
          <el-card class="card thermometer-card" shadow="hover" v-loading="marketTemperatureLoading">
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
          <el-card class="card sector-flow-card" shadow="hover" v-loading="sectorFlowsLoading">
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
                    从指数结构到资金偏好的一屏式鸟瞰（演示数据）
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
import { ElMessage } from 'element-plus';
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

interface MarketOverviewApiItem {
  name: string;
  latest: number;
  change: number;
  changeRate: number;
  amount?: number;
}

interface MarketOverviewApiResponse {
  code: number;
  msg: string;
  data?: MarketOverviewApiItem[];
}

interface IndexTrendApiItem {
  date: string;
  shClose: number;
  hs300Close: number;
}

interface IndexTrendApiResponse {
  code: number;
  msg: string;
  data?: IndexTrendApiItem[];
}

interface MarketTemperatureApiData {
  advanceCount: number;
  declineCount: number;
  flatCount: number;
  advanceDeclineRatio: number;
}

interface MarketTemperatureApiResponse {
  code: number;
  msg: string;
  data?: MarketTemperatureApiData;
}

type IntensityLevel = 'strong' | 'medium' | 'weak';

interface SectorFlowApiResponse {
  code: number;
  msg: string;
  data?: SectorFlow[];
}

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
const marketCards = ref<IndexSnapshot[]>([]);
const thermometer = ref<MarketThermometer | null>(null);
const sectorFlows = ref<SectorFlow[]>([]);
const marketOverviewLoading = ref(false);
const indexTrendLoading = ref(false);
const marketTemperatureLoading = ref(false);
const sectorFlowsLoading = ref(false);
const marketDataTimestamp = ref('-');

const marketRefreshLoading = computed(() =>
  marketOverviewLoading.value ||
  indexTrendLoading.value ||
  marketTemperatureLoading.value ||
  sectorFlowsLoading.value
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

const leadingIndexText = computed(() => {
  if (!marketCards.value.length) {
    return '等待数据加载';
  }
  const sorted = [...marketCards.value].sort(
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

const formatYiAmount = (amountInYi: number) => {
  const normalizedAmount = Number.isFinite(Number(amountInYi)) ? Number(amountInYi) : 0;
  return `${normalizedAmount.toFixed(2)} 亿`;
};

const formatAmount = (amount: number) => {
  const normalizedAmount = Number.isFinite(Number(amount)) ? Number(amount) : 0;
  return `${(normalizedAmount / 1e8).toFixed(2)} 亿`;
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
        left: 40,
        right: 20,
        top: 40,
        bottom: 30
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
          color: '#8C9BC5'
        }
      },
      yAxis: {
        type: 'value',
        scale: true,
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
        scale: true,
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

const fetchIndexTrend = async (): Promise<void> => {
  indexTrendLoading.value = true;
  const controller = new AbortController();
  const timeoutId = window.setTimeout(() => {
    controller.abort();
  }, 5000);

  try {
    const response = await fetch('http://127.0.0.1:5000/api/market/trend', {
      method: 'GET',
      signal: controller.signal
    });

    if (!response.ok) {
      throw new Error('HTTP 请求失败');
    }

    const result = (await response.json()) as IndexTrendApiResponse;
    if (result.code !== 200 || !Array.isArray(result.data) || result.data.length === 0) {
      throw new Error('业务码异常或数据为空');
    }

    indexSeries.value = result.data.map((item) => ({
      date: String(item.date),
      shClose: Number.isFinite(Number(item.shClose)) ? Number(item.shClose) : 0,
      hs300Close: Number.isFinite(Number(item.hs300Close)) ? Number(item.hs300Close) : 0
    }));
    updateMarketTimestamp();
  } catch (error) {
    if (error instanceof DOMException && error.name === 'AbortError') {
      ElMessage.error('指数走势请求超时，已保留上次可用数据');
    } else {
      ElMessage.error('指数走势获取失败，已保留上次可用数据');
    }
    applyTrendFallback();
  } finally {
    window.clearTimeout(timeoutId);
    indexTrendLoading.value = false;
  }
};

const fetchMarketOverview = async (): Promise<void> => {
  marketOverviewLoading.value = true;
  const controller = new AbortController();
  const timeoutId = window.setTimeout(() => {
    controller.abort();
  }, 5000);

  try {
    const response = await fetch('http://127.0.0.1:5000/api/market/overview', {
      method: 'GET',
      signal: controller.signal
    });

    if (!response.ok) {
      throw new Error('HTTP 请求失败');
    }

    const result = (await response.json()) as MarketOverviewApiResponse;
    if (result.code !== 200 || !Array.isArray(result.data) || result.data.length === 0) {
      throw new Error('业务码异常或数据为空');
    }

    marketCards.value = buildIndexSnapshotsFromApi(result.data);
    updateMarketTimestamp();
  } catch (error) {
    if (error instanceof DOMException && error.name === 'AbortError') {
      ElMessage.error('市场数据请求超时，已自动降级为演示数据');
    } else {
      ElMessage.error('市场数据获取失败，已自动降级为演示数据');
    }
    applyOverviewFallback();
  } finally {
    window.clearTimeout(timeoutId);
    marketOverviewLoading.value = false;
  }
};

const fetchMarketTemperature = async (): Promise<void> => {
  marketTemperatureLoading.value = true;
  const controller = new AbortController();
  const timeoutId = window.setTimeout(() => {
    controller.abort();
  }, 5000);

  try {
    const response = await fetch('http://127.0.0.1:5000/api/market/temperature', {
      method: 'GET',
      signal: controller.signal
    });

    if (!response.ok) {
      throw new Error('HTTP 请求失败');
    }

    const result = (await response.json()) as MarketTemperatureApiResponse;
    if (result.code !== 200 || !result.data) {
      throw new Error('业务码异常或数据为空');
    }

    thermometer.value = mapTemperatureApiToView(result.data);
    updateMarketTimestamp();
  } catch (error) {
    if (error instanceof DOMException && error.name === 'AbortError') {
      ElMessage.error('市场温度计请求超时，已自动降级为演示数据');
    } else {
      ElMessage.error('市场温度计获取失败，已自动降级为演示数据');
    }
    applyTemperatureFallback();
  } finally {
    window.clearTimeout(timeoutId);
    marketTemperatureLoading.value = false;
  }
};

const fetchSectorFlows = async (): Promise<void> => {
  sectorFlowsLoading.value = true;
  const controller = new AbortController();
  const timeoutId = window.setTimeout(() => {
    controller.abort();
  }, 5000);

  try {
    const response = await fetch('http://127.0.0.1:5000/api/market/sector-flows', {
      method: 'GET',
      signal: controller.signal
    });

    if (!response.ok) {
      throw new Error('HTTP 请求失败');
    }

    const result = (await response.json()) as SectorFlowApiResponse;
    if (result.code !== 200 || !Array.isArray(result.data) || result.data.length === 0) {
      throw new Error('业务码异常或数据为空');
    }

    sectorFlows.value = result.data.map((item) => ({
      name: String(item.name),
      netInflow: Number.isFinite(Number(item.netInflow)) ? Number(item.netInflow) : 0,
      direction: item.direction === 'out' ? 'out' : 'in',
      intensity: item.intensity === 'strong' || item.intensity === 'medium' || item.intensity === 'weak'
        ? item.intensity
        : 'weak'
    }));
    updateMarketTimestamp();
  } catch (error) {
    if (error instanceof DOMException && error.name === 'AbortError') {
      ElMessage.error('行业资金流请求超时，已自动降级为演示数据');
    } else {
      ElMessage.error('行业资金流获取失败，已自动降级为演示数据');
    }
    applySectorFlowsFallback();
  } finally {
    window.clearTimeout(timeoutId);
    sectorFlowsLoading.value = false;
  }
};

const fetchAllMarketModules = async (): Promise<void> => {
  await Promise.allSettled([
    fetchIndexTrend(),
    fetchMarketOverview(),
    fetchMarketTemperature(),
    fetchSectorFlows()
  ]);
};

const handleRefreshAll = (): void => {
  void fetchAllMarketModules();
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
  initTrendChart();
  void fetchAllMarketModules();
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
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 12px;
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

