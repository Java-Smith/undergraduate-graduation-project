<template>
  <el-container class="fund-app-page">
    <!-- 顶部 Header -->
    <el-header class="app-header">
      <div class="header-left">
        <span class="logo-badge">AI</span>
        <!-- 避免与 App.vue 全局标题重复，突出“基金分析助手”页面语义 -->
        <span class="header-title">基金分析助手</span>
      </div>
      <div class="header-right">
        <span class="header-subtitle">基于大模型的智能投研面板 · Demo</span>
      </div>
    </el-header>

    <el-main class="app-main">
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
          ✨ AI 深度诊断
        </el-button>
      </div>

      <!-- 主体左右分栏 -->
      <div class="content-row-wrapper">
        <div class="content-grid">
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
                    <el-button
                      plain
                      :loading="isAddingToWatchlist"
                      :disabled="isAddingToWatchlist || isLoading"
                      class="watchlist-btn"
                      :type="isCurrentFundWatchlisted ? 'danger' : 'success'"
                      @click="handleToggleWatchlist"
                    >
                      {{
                        isCurrentFundWatchlisted
                          ? '⭐ 取消自选'
                          : '⭐ 加入自选'
                      }}
                    </el-button>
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
                    <span class="value-strong">{{ fundBaseInfo?.nav.toFixed(4) }}</span>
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
                  <el-descriptions-item label="近一年收益率">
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
                  <el-descriptions-item label="夏普比率">
                    <span class="value-strong">
                      {{ fundBaseInfo?.sharpeRatio.toFixed(2) }}
                    </span>
                  </el-descriptions-item>
                  <el-descriptions-item label="最大回撤">
                    <span class="value-tag negative">
                      {{ formatPercent(fundBaseInfo?.maxDrawdown || 0) }}
                    </span>
                  </el-descriptions-item>
                </el-descriptions>
              </div>
              <div v-else-if="isLoading" class="fund-base-skeleton">
                <el-skeleton :rows="6" animated />
              </div>
              <div v-else class="fund-base-placeholder">
                <p>请先在顶部输入基金代码并点击「获取数据」，系统将优先请求真实后端接口。</p>
                <p class="hint">若真实接口失败，系统会自动降级为模拟数据展示。</p>
              </div>
            </el-card>

            <!-- 卡片 B：净值走势图表 -->
            <el-card class="card nav-chart-card" shadow="hover">
              <template #header>
                <div class="card-header">
                  <span>近 6 个月单位净值走势</span>
                  <span class="card-header-sub">
                    平滑折线 + 半透明面积渐变 · 金融科技蓝
                  </span>
                </div>
              </template>

              <div class="chart-wrapper">
                <FundTrendChart
                  :dates="navChartDates"
                  :series="navChartSeries"
                  :height="260"
                />
                <div v-if="isLoading" class="chart-mask">
                  <p>正在加载净值数据...</p>
                  <el-skeleton :rows="3" animated style="width: 100%" />
                </div>
                <div v-else-if="!hasData" class="chart-mask">
                  <p>等待加载基金净值数据</p>
                </div>
              </div>
            </el-card>

            <!-- 卡片 C：重仓股与行业分布（左下角新增） -->
            <el-card class="card holding-card" shadow="hover">
              <template #header>
                <div class="card-header">
                  <span>基金持仓与行业分布</span>
                  <span class="card-header-sub">Top10 重仓股 + 环形图</span>
                </div>
              </template>

              <div class="holding-grid">
                <div class="position-panel">
                  <p class="panel-title">重仓股明细（Top 10）</p>
                  <div v-if="fundPositions.length > 0" class="position-list">
                    <div
                      v-for="(item, index) in fundPositions"
                      :key="`${item.stockCode ?? item.stockName}-${index}`"
                      class="position-item"
                    >
                      <span class="position-rank">{{ index + 1 }}</span>
                      <span class="position-name">{{ item.stockName }}</span>
                      <span class="position-ratio">{{ item.positionRatio.toFixed(2) }}%</span>
                    </div>
                  </div>
                  <div v-else class="holding-empty">
                    {{ fundHoldingMessage }}
                  </div>
                </div>

                <div class="industry-panel">
                  <p class="panel-title">行业分布</p>
                  <IndustryDonutChart
                    :data="industryDistribution"
                    :height="220"
                    :empty-text="fundHoldingMessage"
                  />
                </div>
              </div>
            </el-card>
          </section>

          <!-- 右侧：AI 智能交互面板 -->
          <section class="right-panel">
            <el-card class="card ai-card" shadow="hover">
              <template #header>
                <div class="card-header">
                  <span>AI 智能分析与追问</span>
                  <span class="card-header-sub">
                    大模型诊断报告 · 对话式交互
                  </span>
                </div>
              </template>

              <div class="ai-panel">
                <div class="ai-report-section">
                  <div class="section-title">
                    <span class="dot"></span>
                    <span>AI 诊断报告</span>
                  </div>
                  <el-scrollbar class="ai-report-scroll">
                    <div
                      class="ai-report-content"
                      v-html="formattedAiReport"
                    ></div>
                  </el-scrollbar>
                </div>

                <div class="ai-chat-section">
                  <div class="section-title">
                    <span class="dot secondary"></span>
                    <span>追问交互区</span>
                  </div>

                  <el-scrollbar class="chat-messages">
                    <div
                      v-for="msg in chatMessages"
                      :key="msg.id"
                      class="chat-message-row"
                      :class="msg.role"
                    >
                      <div class="avatar" v-if="msg.role === 'ai'">
                        <span>AI</span>
                      </div>
                      <div class="message-bubble" v-html="formatChatContent(msg.content)"></div>
                      <div class="avatar user" v-if="msg.role === 'user'">
                        <span>我</span>
                      </div>
                    </div>
                    <div v-if="chatMessages.length === 0" class="chat-empty">
                      你可以在这里就该基金的风险、风格、适合人群等继续追问 AI 助手。
                    </div>
                  </el-scrollbar>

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
                      :disabled="!hasData || !chatInput.trim()"
                      @click="handleSendMessage"
                    >
                      发送
                    </el-button>
                  </div>
                  <div v-if="!hasData" class="chat-disabled-tip">
                    为保证上下文一致，请先完成基金数据获取，再开始与 AI 进行追问对话。
                  </div>
                </div>
              </div>
            </el-card>
          </section>
        </div>
      </div>
    </el-main>
  </el-container>
</template>

<script setup lang="ts">
import {
  ref,
  computed,
  onMounted
} from 'vue';
import { ElMessage } from 'element-plus';
import { useRoute } from 'vue-router';
import { useWatchlistStore } from '../stores/watchlistStore';
import FundTrendChart from '../components/FundTrendChart.vue';
import IndustryDonutChart from '../components/IndustryDonutChart.vue';

interface FundBaseInfo {
  code: string;
  name: string;
  nav: number;
  dailyGrowthRate: number; // 日增长率
  oneYearReturn: number; // 近一年收益
  sharpeRatio: number;
  maxDrawdown: number;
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
}

interface ChatMessage {
  id: number;
  role: 'user' | 'ai';
  content: string;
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
  message: '暂无持仓公开数据'
});

const watchlistStore = useWatchlistStore();

// 加入自选时的局部 loading（避免和 Watchlist 列表的全局 loading 互相干扰）
const isAddingToWatchlist = ref(false);

// 当前已加载的基金是否在自选库中
const isCurrentFundWatchlisted = computed(() => {
  const currentCode = fundBaseInfo.value?.code;
  if (!currentCode) return false;
  return watchlistStore.isFundWatchlisted(currentCode);
});

const aiReport = ref(
  '等待获取数据后，点击 <strong>AI 深度诊断</strong> 生成针对该基金的趋势研判、风险提示与投资建议。'
);
const aiLoading = ref(false);

const chatMessages = ref<ChatMessage[]>([]);
const chatInput = ref('');

const chatPlaceholder = computed(
  () => '向 AI 助手提问关于该基金的更多细节，例如：风险点、适宜人群、持有周期建议等...'
);

// 图表数据准备：把 ECharts option 逻辑交给 FundTrendChart 组件复用
const navChartDates = computed(() => navSeries.value.map((d) => d.date));
const navChartSeries = computed(() => {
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
const fundHoldingMessage = computed(() => {
  const normalizedMessage = String(fundHolding.value.message || '').trim();
  return normalizedMessage || '暂无持仓公开数据';
});

// 工具函数：百分比格式化
const formatPercent = (v: number) =>
  `${(v * 100).toFixed(2)}%`;

// 生成模拟净值数据（近 6 个月，按周）
const generateMockNavData = (): NavPoint[] => {
  const points: NavPoint[] = [];
  const now = new Date();
  const weeks = 24; // 约 6 个月
  let value = 1.2;

  for (let i = weeks - 1; i >= 0; i--) {
    const d = new Date(now);
    d.setDate(d.getDate() - i * 7);
    // 随机微小波动
    const drift = (Math.random() - 0.4) * 0.03;
    value = Math.max(0.8, value * (1 + drift));

    const month = (d.getMonth() + 1).toString().padStart(2, '0');
    const day = d.getDate().toString().padStart(2, '0');
    points.push({
      date: `${d.getFullYear()}-${month}-${day}`,
      value: parseFloat(value.toFixed(4))
    });
  }

  return points;
};

// 模拟基础概况数据
const mockFundBaseInfo = (code: string): FundBaseInfo => {
  return {
    code,
    name: '华夏成长精选混合',
    nav: 1.2578,
    dailyGrowthRate: 0.0087,
    oneYearReturn: 0.1532,
    sharpeRatio: 1.37,
    maxDrawdown: -0.1825
  };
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

const normalizeFundHoldingPayload = (
  payload: FundHoldingPayload | null | undefined
): FundHoldingPayload => {
  if (!payload || typeof payload !== 'object') {
    return {
      positions: [],
      industryDistribution: [],
      message: '暂无持仓公开数据'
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

  if (normalizedPositions.length > 0) {
    return {
      positions: normalizedPositions,
      industryDistribution: normalizedIndustryDistribution,
      message: message || ''
    };
  }

  return {
    positions: [],
    industryDistribution: normalizedIndustryDistribution,
    message: message || '暂无持仓公开数据'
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
  hasData.value = false;
  fundBaseInfo.value = null;
  navSeries.value = [];
  fundHolding.value = {
    positions: [],
    industryDistribution: [],
    message: '暂无持仓公开数据'
  };
  aiReport.value =
    '正在等待最新基金数据加载完成，随后可通过 <strong>AI 深度诊断</strong> 获取智能分析报告。';
  chatMessages.value = [];

  try {
    const response = await fetch(`http://127.0.0.1:5000/api/fund/detail/${code}`, {
      method: 'GET'
    });

    if (!response.ok) {
      throw new Error('HTTP 请求失败');
    }

    const result = await response.json() as {
      code: number;
      msg: string;
      data?: Partial<FundBaseInfo> & {
        history?: FundHistoryPayload | null;
        fundHolding?: FundHoldingPayload | null;
      };
    };

    if (result.code !== 200 || !result.data) {
      throw new Error('业务码异常');
    }

    if (requestId !== fundFetchRequestId) return;

    const historyNavSeries = buildNavSeriesFromHistory(result.data.history);
    const fallbackNavSeries = generateMockNavData();
    const chartNavSeries = historyNavSeries.length > 0 ? historyNavSeries : fallbackNavSeries;
    const normalizedHolding = normalizeFundHoldingPayload(result.data.fundHolding);

    fundBaseInfo.value = {
      code: String(result.data.code ?? code),
      name: String(result.data.name ?? `基金${code}`),
      nav: Number(result.data.nav ?? 0),
      dailyGrowthRate: Number(result.data.dailyGrowthRate ?? 0),
      oneYearReturn: Number(result.data.oneYearReturn ?? 0),
      sharpeRatio: Number(result.data.sharpeRatio ?? 0),
      maxDrawdown: Number(result.data.maxDrawdown ?? 0),
      fundHolding: normalizedHolding
    };
    fundHolding.value = normalizedHolding;
    navSeries.value = chartNavSeries;
    hasData.value = chartNavSeries.length > 0;

    if (historyNavSeries.length > 0) {
      ElMessage.success('基金数据已加载（真实净值走势）');
    } else {
      ElMessage.warning('真实基础数据已加载，走势图已自动降级为演示序列');
    }
  } catch (error) {
    if (requestId !== fundFetchRequestId) return;

    console.warn('⚠️ 真实接口连接失败，触发自动降级 Mock 数据', error);
    ElMessage.warning('未连接到后端，已自动切换为演示数据');

    const mockNavSeries = generateMockNavData();
    const mockBaseInfo = mockFundBaseInfo(code);

    fundBaseInfo.value = mockBaseInfo;
    fundHolding.value = {
      positions: [],
      industryDistribution: [],
      message: '暂无持仓公开数据'
    };
    navSeries.value = mockNavSeries;
    hasData.value = mockNavSeries.length > 0;
  } finally {
    if (requestId !== fundFetchRequestId) return;
    isLoading.value = false;
  }
};

const handleFetchData = () => {
  void fetchFundData(searchCode.value);
};

// AI 深度诊断
const handleRunAIDiagnosis = () => {
  if (!hasData.value || !fundBaseInfo.value) return;

  aiLoading.value = true;
  aiReport.value = 'AI 正在对该基金进行多维度分析，请稍候...';

  setTimeout(() => {
    const info = fundBaseInfo.value!;
    aiReport.value =
      `
<strong>一、趋势研判</strong><br/>
- 该基金当前单位净值约为 <strong>${info.nav.toFixed(
        4
      )}</strong>，近一年收益率约为 <strong>${formatPercent(
        info.oneYearReturn
      )}</strong>。<br/>
- 从近 6 个月净值曲线来看，整体呈现 <strong>震荡中枢上移</strong> 的结构，阶段性回撤后能够较快修复。<br/>
- 夏普比率约为 <strong>${info.sharpeRatio.toFixed(
        2
      )}</strong>，处于同类基金中等偏上水平，<strong>单位风险下获取收益的能力较为稳健</strong>。<br/><br/>

<strong>二、风险提示</strong><br/>
- 历史最大回撤约为 <strong>${formatPercent(
        info.maxDrawdown
      )}</strong>，说明在极端行情下净值仍可能出现较大波动。<br/>
- 风险来源主要包括：<br/>
&nbsp;&nbsp;1）权益资产占比较高，对市场系统性风险较敏感；<br/>
&nbsp;&nbsp;2）行业集中度可能偏高，需关注单一赛道回调风险；<br/>
&nbsp;&nbsp;3）短期申赎行为可能放大净值波动。<br/><br/>

<strong>三、投资建议（仅为模型示例结论）</strong><br/>
- 更适合风险承受能力中等及以上、<strong>有 2-3 年持有周期</strong>的投资者，用于配置成长风格权益资产。<br/>
- 建议采用 <strong>分批建仓 + 定投</strong> 的方式平滑入场时点风险，避免一次性重仓。<br/>
- 可将其作为 “成长型” 资产组合的一部分，<strong>控制单只基金仓位占整体资产的比例</strong>，与稳健型产品搭配。<br/><br/>

以上结论均基于历史模拟数据，<strong>不构成任何实质性投资建议</strong>，真实投前仍需结合个人风险偏好与市场环境综合判断。
`.trim();

    aiLoading.value = false;
  }, 1200);
};

// 聊天内容简单 HTML 处理
const formatChatContent = (content: string) => {
  return content.replace(/\n/g, '<br/>');
};

// 发送对话消息（Mock）
let chatId = 1;
const handleSendMessage = () => {
  if (!chatInput.value.trim() || !hasData.value) return;

  const userMsg: ChatMessage = {
    id: chatId++,
    role: 'user',
    content: chatInput.value.trim()
  };
  chatMessages.value.push(userMsg);

  chatInput.value = '';

  // 简单的 Mock AI 回复
  const aiMsg: ChatMessage = {
    id: chatId++,
    role: 'ai',
    content:
      '这是基于当前基金画像生成的示例回答（前端 Mock）：\n\n' +
      '1）从仓位与波动特征看，本基金适合用作中长期配置标的，可与货币/债券产品进行组合分散风险；\n' +
      '2）如果你更关心某一方面，例如回撤控制、行业分布或持有人结构，可以进一步提出更具体的问题；\n' +
      '3）所有结论均为演示用途，不代表真实投资建议。'
  };

  setTimeout(() => {
    chatMessages.value.push(aiMsg);
  }, 600);
};

// AI 报告格式化（将简单 Markdown 替换为 HTML）
const formattedAiReport = computed(() => {
  return aiReport.value
    .replace(/\n/g, '<br/>')
    .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
});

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

onMounted(() => {
  // 页面进入后先刷新自选列表，保证“加入/取消自选”按钮状态正确
  void watchlistStore.refresh().catch(() => {
    ElMessage.error('加载自选失败，请稍后重试。');
  });

  const queryCode = getCodeFromRouteQuery();
  if (!queryCode) {
    return;
  }

  searchCode.value = queryCode;
  void fetchFundData(queryCode);
});

/**
 * 将当前基金加入自选库（调用 API 模拟层）
 * 注意：如果已在自选库中，则按钮会 disabled，这里仍保留防御性校验。
 */
const handleToggleWatchlist = async () => {
  if (!fundBaseInfo.value) {
    ElMessage.warning('请先加载基金数据后再加入自选。');
    return;
  }

  if (isAddingToWatchlist.value) return;

  isAddingToWatchlist.value = true;
  try {
    const currentCode = fundBaseInfo.value.code;
    const currentName = fundBaseInfo.value.name;
    if (isCurrentFundWatchlisted.value) {
      await watchlistStore.removeFromWatchlistByCode(currentCode);
      ElMessage.success('已取消自选');
    } else {
      await watchlistStore.addToWatchlist({
        fundCode: currentCode,
        fundName: currentName
      });
      ElMessage.success('已加入自选');
    }
  } catch {
    ElMessage.error('操作自选失败，请稍后重试。');
  } finally {
    isAddingToWatchlist.value = false;
  }
};
</script>

<style scoped>
.fund-app-page {
  min-height: 100vh;
  background: radial-gradient(circle at top left, #0b1635 0, #050816 45%, #020617 100%);
  color: #e5edff;
}

/* 顶部 Header */
.app-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 64px;
  padding: 0 32px;
  box-sizing: border-box;
  backdrop-filter: blur(12px);
  background: linear-gradient(90deg, rgba(15, 23, 42, 0.95), rgba(15, 23, 42, 0.85));
  border-bottom: 1px solid rgba(148, 163, 184, 0.4);
}

.header-left {
  display: flex;
  align-items: center;
  gap: 8px;
}

.logo-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 28px;
  height: 28px;
  border-radius: 999px;
  background: linear-gradient(135deg, #2563eb, #22c55e);
  color: #f9fafb;
  font-size: 13px;
  font-weight: 700;
}

.header-title {
  font-size: 18px;
  font-weight: 600;
  letter-spacing: 0.04em;
}

.header-right {
  font-size: 12px;
  color: #9ca3af;
}

.header-subtitle {
  opacity: 0.8;
}

/* 主体区域 */
.app-main {
  padding: 16px 32px 24px;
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
  margin-bottom: 4px;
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
}

.content-grid {
  height: 100%;
  display: grid;
  grid-template-columns: minmax(0, 2fr) minmax(0, 1fr);
  gap: 12px;
}

.left-panel,
.right-panel {
  min-height: 0;
  display: flex;
  flex-direction: column;
  gap: 12px;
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
}

.watchlist-btn {
  /* “自选按钮”在暗色背景上更醒目 */
  white-space: nowrap;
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
  font-weight: 400;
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
  min-height: 300px;
}

.holding-grid {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
  gap: 12px;
}

.position-panel,
.industry-panel {
  min-height: 220px;
  border: 1px solid rgba(51, 65, 85, 0.85);
  border-radius: 10px;
  padding: 10px;
  background: rgba(15, 23, 42, 0.55);
}

.panel-title {
  margin: 0 0 8px;
  font-size: 12px;
  color: #9ca3af;
}

.position-list {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.position-item {
  display: grid;
  grid-template-columns: 22px minmax(0, 1fr) auto;
  align-items: center;
  gap: 8px;
  padding: 6px 8px;
  border-radius: 8px;
  background: rgba(30, 41, 59, 0.55);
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

.position-ratio {
  font-size: 12px;
  color: #93c5fd;
}

.holding-empty {
  min-height: 180px;
  display: flex;
  align-items: center;
  justify-content: center;
  text-align: center;
  font-size: 13px;
  color: #94a3b8;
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
  height: 100%;
  display: flex;
  flex-direction: column;
}

.ai-card :deep(.el-card__body) {
  flex: 1;
  display: flex;
}

.ai-panel {
  display: flex;
  flex-direction: column;
  gap: 12px;
  width: 100%;
  height: 100%;
}

.section-title {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  color: #9ca3af;
  margin-bottom: 6px;
}

.dot {
  width: 6px;
  height: 6px;
  border-radius: 999px;
  background: #22c55e;
}

.dot.secondary {
  background: #3b82f6;
}

/* AI 报告区 */
.ai-report-section {
  flex: 1;
  min-height: 160px;
  display: flex;
  flex-direction: column;
}

.ai-report-scroll {
  flex: 1;
  padding: 8px 10px;
  border-radius: 10px;
  border: 1px solid rgba(51, 65, 85, 0.9);
  background: radial-gradient(circle at top left, rgba(37, 99, 235, 0.17), transparent 55%),
    rgba(15, 23, 42, 0.92);
}

.ai-report-content {
  font-size: 12px;
  line-height: 1.7;
  color: #d1d5db;
}

/* 聊天区 */
.ai-chat-section {
  border-top: 1px solid rgba(31, 41, 55, 0.9);
  padding-top: 6px;
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.chat-messages {
  height: 220px;
  padding: 4px 2px 4px 0;
}

.chat-message-row {
  display: flex;
  margin-bottom: 6px;
  font-size: 12px;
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
  max-width: 78%;
  padding: 6px 10px;
  border-radius: 14px;
  line-height: 1.6;
  word-break: break-word;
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

.chat-empty {
  font-size: 12px;
  color: #6b7280;
  padding: 6px 0;
}

.chat-input-row {
  display: flex;
  align-items: flex-end;
  gap: 6px;
  margin-top: 4px;
}

.chat-input {
  flex: 1;
}

.chat-send-btn {
  flex: 0 0 auto;
}

.chat-disabled-tip {
  font-size: 11px;
  color: #6b7280;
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

