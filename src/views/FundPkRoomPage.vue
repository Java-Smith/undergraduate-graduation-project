<template>
  <el-container class="fund-pk-page">
    <el-main class="pk-main">
      <!-- 顶部双输入控制台 -->
      <div class="pk-toolbar">
        <div class="pk-input-group">
          <el-input
            v-model="leftCode"
            placeholder="左侧基金代码，如：000001"
            class="pk-input"
            clearable
          >
            <template #prepend>
              <span class="pk-input-label">基金 A</span>
            </template>
          </el-input>

          <el-input
            v-model="rightCode"
            placeholder="右侧基金代码，如：000002"
            class="pk-input"
            clearable
          >
            <template #prepend>
              <span class="pk-input-label">基金 B</span>
            </template>
          </el-input>
        </div>

        <div class="pk-actions">
          <el-button
            type="primary"
            :loading="isFetchingBoth"
            class="pk-btn"
            @click="debouncedHandleFetchBoth"
          >
            获取数据
          </el-button>
          <el-button
            type="success"
            :disabled="!pkReady || pkSummaryLoading"
            :loading="pkSummaryLoading"
            class="pk-btn"
            @click="handleRunPkSummary"
          >
            ✨ AI 对比总结
          </el-button>
        </div>
      </div>

      <!-- 主体：左右基金指标卡片 + 净值对比图 + AI 总结 -->
      <div class="pk-content">
        <!-- 左右基金基础信息 -->
        <el-row :gutter="0" class="pk-row">
          <el-col :span="12" class="pk-side">
            <el-card class="pk-side-card" shadow="hover">
              <template #header>
                <div class="card-header">
                  <span>基金 A 概况</span>
                  <span
                    v-if="leftFundDetail"
                    class="card-header-tag"
                  >
                    {{ leftFundDetail.baseInfo.code }} · {{ leftFundDetail.baseInfo.name }}
                  </span>
                  <span v-else class="card-header-tag placeholder">
                    等待加载左侧基金数据
                  </span>
                </div>
              </template>

              <div v-if="leftLoading" class="pk-loading">
                <el-skeleton :rows="4" animated />
              </div>
              <div v-else-if="leftError" class="pk-error">
                {{ leftError }}
              </div>
              <div v-else-if="leftFundDetail" class="pk-descriptions-wrapper">
                <el-descriptions
                  :column="2"
                  border
                  size="small"
                  class="pk-descriptions"
                >
                  <el-descriptions-item label="基金名称">
                    {{ leftFundDetail.baseInfo.name }}
                  </el-descriptions-item>
                  <el-descriptions-item label="基金代码">
                    {{ leftFundDetail.baseInfo.code }}
                  </el-descriptions-item>
                  <el-descriptions-item label="当前单位净值">
                    <span class="value-strong">
                      {{ leftFundDetail.baseInfo.nav.toFixed(4) }}
                    </span>
                  </el-descriptions-item>
                  <el-descriptions-item label="近一年收益率">
                    <span
                      :class="[
                        'value-tag',
                        leftFundDetail.baseInfo.oneYearReturn >= 0 ? 'positive' : 'negative'
                      ]"
                    >
                      {{ formatPercent(leftFundDetail.baseInfo.oneYearReturn) }}
                    </span>
                  </el-descriptions-item>
                  <el-descriptions-item label="夏普比率">
                    <span class="value-strong">
                      {{ leftFundDetail.baseInfo.sharpeRatio.toFixed(2) }}
                    </span>
                  </el-descriptions-item>
                  <el-descriptions-item label="最大回撤">
                    <span class="value-tag negative">
                      {{ formatPercent(leftFundDetail.baseInfo.maxDrawdown) }}
                    </span>
                  </el-descriptions-item>
                </el-descriptions>
              </div>
              <div v-else class="pk-placeholder">
                <p>请在顶部输入左侧基金代码并点击「获取数据」。</p>
                <p class="hint">
                  将并发请求真实接口并展示基金最新概况。
                </p>
              </div>
            </el-card>
          </el-col>

          <el-col :span="12" class="pk-side">
            <el-card class="pk-side-card" shadow="hover">
              <template #header>
                <div class="card-header">
                  <span>基金 B 概况</span>
                  <span
                    v-if="rightFundDetail"
                    class="card-header-tag"
                  >
                    {{ rightFundDetail.baseInfo.code }} · {{ rightFundDetail.baseInfo.name }}
                  </span>
                  <span v-else class="card-header-tag placeholder">
                    等待加载右侧基金数据
                  </span>
                </div>
              </template>

              <div v-if="rightLoading" class="pk-loading">
                <el-skeleton :rows="4" animated />
              </div>
              <div v-else-if="rightError" class="pk-error">
                {{ rightError }}
              </div>
              <div v-else-if="rightFundDetail" class="pk-descriptions-wrapper">
                <el-descriptions
                  :column="2"
                  border
                  size="small"
                  class="pk-descriptions"
                >
                  <el-descriptions-item label="基金名称">
                    {{ rightFundDetail.baseInfo.name }}
                  </el-descriptions-item>
                  <el-descriptions-item label="基金代码">
                    {{ rightFundDetail.baseInfo.code }}
                  </el-descriptions-item>
                  <el-descriptions-item label="当前单位净值">
                    <span class="value-strong">
                      {{ rightFundDetail.baseInfo.nav.toFixed(4) }}
                    </span>
                  </el-descriptions-item>
                  <el-descriptions-item label="近一年收益率">
                    <span
                      :class="[
                        'value-tag',
                        rightFundDetail.baseInfo.oneYearReturn >= 0 ? 'positive' : 'negative'
                      ]"
                    >
                      {{ formatPercent(rightFundDetail.baseInfo.oneYearReturn) }}
                    </span>
                  </el-descriptions-item>
                  <el-descriptions-item label="夏普比率">
                    <span class="value-strong">
                      {{ rightFundDetail.baseInfo.sharpeRatio.toFixed(2) }}
                    </span>
                  </el-descriptions-item>
                  <el-descriptions-item label="最大回撤">
                    <span class="value-tag negative">
                      {{ formatPercent(rightFundDetail.baseInfo.maxDrawdown) }}
                    </span>
                  </el-descriptions-item>
                </el-descriptions>
              </div>
              <div v-else class="pk-placeholder">
                <p>请在顶部输入右侧基金代码并点击「获取数据」。</p>
                <p class="hint">
                  将并发请求真实接口并展示基金最新概况。
                </p>
              </div>
            </el-card>
          </el-col>
        </el-row>

        <!-- 净值双线对比图 -->
        <el-card class="pk-chart-card" shadow="hover">
          <template #header>
            <div class="card-header">
              <span>近 6 个月单位净值对比</span>
              <span class="card-header-sub">
                双线对比 · 一眼看出谁更稳
              </span>
            </div>
          </template>

          <div class="chart-wrapper">
            <FundTrendChart
              :dates="pkChartDates"
              :series="pkChartSeries"
              :height="260"
            />
            <div v-if="!hasPkNavSeries" class="chart-mask">
              <p>等待基金净值数据加载完成</p>
              <el-skeleton :rows="3" animated style="width: 100%" />
              <p class="hint">在顶部输入基金代码并点击「获取数据」后，将自动渲染净值对比曲线。</p>
            </div>
          </div>
        </el-card>

        <!-- 指标横向对比表 -->
        <el-card class="pk-chart-card" shadow="hover">
          <template #header>
            <div class="card-header">
              <span>基金核心指标对比</span>
              <span class="card-header-sub">
                并发拉取真实数据 · 横向 PK
              </span>
            </div>
          </template>

          <el-table
            :data="pkComparisonRows"
            size="small"
            border
            class="pk-comparison-table"
          >
            <el-table-column prop="metric" label="对比维度" min-width="120" />
            <el-table-column prop="left" label="基金 A" min-width="180" />
            <el-table-column prop="right" label="基金 B" min-width="180" />
          </el-table>
        </el-card>

        <!-- AI 对比总结 -->
        <el-card class="pk-ai-card" shadow="hover">
          <template #header>
            <div class="card-header">
              <span>AI 基金对比总结</span>
              <span class="card-header-sub">
                从收益、风险与适配人群三个维度客观比较两只基金
              </span>
            </div>
          </template>

          <div class="pk-ai-body">
            <div v-if="pkSummaryError" class="pk-error">
              {{ pkSummaryError }}
            </div>
            <div
              v-else
              class="pk-ai-content"
              v-html="formattedPkSummary"
            ></div>
          </div>
        </el-card>
      </div>
    </el-main>
  </el-container>
</template>

<script setup lang="ts">
import {
  computed,
  onBeforeUnmount,
  onMounted,
  ref
} from 'vue';
import { ElMessage } from 'element-plus';
import FundTrendChart from '../components/FundTrendChart.vue';

interface FundPerformanceMetrics {
  code: string;
  name: string;
  nav: number;
  oneYearReturn: number;
  sharpeRatio: number;
  maxDrawdown: number;
}

interface FundNavSeriesPoint {
  date: string;
  value: number;
}

interface FundHistoryPayload {
  dates: string[];
  values: number[];
}

interface FundInfoApiData {
  code?: string;
  name?: string;
  nav?: number;
  oneYearReturn?: number;
  sharpeRatio?: number;
  maxDrawdown?: number;
  history?: FundHistoryPayload | null;
}

interface FundInfoApiResponse {
  code: number;
  msg: string;
  data?: FundInfoApiData;
}

interface FundDetailForPk {
  baseInfo: FundPerformanceMetrics;
  navSeries: FundNavSeriesPoint[];
}

interface FundPkSummaryRequest {
  leftFund: FundPerformanceMetrics;
  rightFund: FundPerformanceMetrics;
}

const leftCode = ref('011598');
const rightCode = ref('320007');

const isFetchingBoth = ref(false);

const leftFundDetail = ref<FundDetailForPk | null>(null);
const rightFundDetail = ref<FundDetailForPk | null>(null);

const leftLoading = ref(false);
const rightLoading = ref(false);
const leftError = ref('');
const rightError = ref('');

const pkSummaryContent = ref(
  '请先完成两只基金的数据加载，然后点击上方「AI 对比总结」，系统会生成一段客观的优劣势对比分析（仅作研究参考，不构成投资建议）。'
);
const pkSummaryLoading = ref(false);
const pkSummaryError = ref('');

const pkFundCodes = computed(() => [leftCode.value.trim(), rightCode.value.trim()]);

const pkReady = computed(
  () => !!leftFundDetail.value && !!rightFundDetail.value && !leftError.value && !rightError.value
);

const pkComparisonRows = computed(() => {
  const left = leftFundDetail.value?.baseInfo;
  const right = rightFundDetail.value?.baseInfo;

  return [
    {
      metric: '基金名称',
      left: left?.name ?? '--',
      right: right?.name ?? '--'
    },
    {
      metric: '基金代码',
      left: left?.code ?? '--',
      right: right?.code ?? '--'
    },
    {
      metric: '当前单位净值',
      left: left ? left.nav.toFixed(4) : '--',
      right: right ? right.nav.toFixed(4) : '--'
    },
    {
      metric: '近一年收益率',
      left: left ? formatPercent(left.oneYearReturn) : '--',
      right: right ? formatPercent(right.oneYearReturn) : '--'
    },
    {
      metric: '夏普比率',
      left: left ? left.sharpeRatio.toFixed(2) : '--',
      right: right ? right.sharpeRatio.toFixed(2) : '--'
    },
    {
      metric: '最大回撤',
      left: left ? formatPercent(left.maxDrawdown) : '--',
      right: right ? formatPercent(right.maxDrawdown) : '--'
    }
  ];
});

const pkChartData = computed(() => {
  const availableFundDetails = [leftFundDetail.value, rightFundDetail.value].filter(
    (detail): detail is FundDetailForPk => !!detail && detail.navSeries.length > 0
  );

  if (!availableFundDetails.length) {
    return {
      dates: [] as string[],
      series: [] as Array<{ name: string; color: string; values: Array<number | null> }>
    };
  }

  const toTimestamp = (date: string) => {
    const timestamp = Date.parse(date);
    return Number.isNaN(timestamp) ? Number.MAX_SAFE_INTEGER : timestamp;
  };

  const globalDates = Array.from(
    new Set(availableFundDetails.flatMap((detail) => detail.navSeries.map((point) => point.date)))
  ).sort((a, b) => {
    const diff = toTimestamp(a) - toTimestamp(b);
    return diff !== 0 ? diff : a.localeCompare(b);
  });

  const colors = ['#3B82F6', '#F97316'];

  const series = availableFundDetails.map((detail, index) => {
    const valueMap = new Map(detail.navSeries.map((point) => [point.date, point.value]));

    return {
      name: `${detail.baseInfo.code} · ${detail.baseInfo.name}`,
      color: colors[index % colors.length],
      values: globalDates.map((date) => {
        const value = valueMap.get(date);
        return Number.isFinite(value) ? Number(value) : null;
      })
    };
  });

  return {
    dates: globalDates,
    series
  };
});

const hasPkNavSeries = computed(() => pkChartData.value.series.length > 0);

const pkChartDates = computed(() => pkChartData.value.dates);
const pkChartSeries = computed(() => pkChartData.value.series);

const formatPercent = (v: number) => `${(v * 100).toFixed(2)}%`;

const buildNavSeriesFromHistory = (
  history: FundHistoryPayload | null | undefined
): FundNavSeriesPoint[] => {
  if (!history || !Array.isArray(history.dates) || !Array.isArray(history.values)) {
    return [];
  }

  if (!history.dates.length || history.dates.length !== history.values.length) {
    return [];
  }

  return history.dates.reduce<FundNavSeriesPoint[]>((series, date, index) => {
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

const fetchFundDetailForPk = async (rawCode: string): Promise<FundDetailForPk> => {
  const code = rawCode.trim();
  if (!code) {
    throw new Error('基金代码为空');
  }

  const response = await fetch(`http://127.0.0.1:5000/api/fund/info/${code}`, {
    method: 'GET'
  });

  if (!response.ok) {
    throw new Error(`HTTP ${response.status}`);
  }

  const result = await response.json() as FundInfoApiResponse;
  if (result.code !== 200 || !result.data) {
    throw new Error(result.msg || '接口返回异常');
  }

  const baseInfo: FundPerformanceMetrics = {
    code: String(result.data.code ?? code),
    name: String(result.data.name ?? `基金${code}`),
    nav: Number(result.data.nav ?? 0),
    oneYearReturn: Number(result.data.oneYearReturn ?? 0),
    sharpeRatio: Number(result.data.sharpeRatio ?? 0),
    maxDrawdown: Number(result.data.maxDrawdown ?? 0)
  };

  return {
    baseInfo,
    navSeries: buildNavSeriesFromHistory(result.data.history)
  };
};

const fetchPkFundsData = async (codes: string[]): Promise<Array<FundDetailForPk | null>> => {
  return Promise.all(
    codes.map(async (code) => {
      try {
        return await fetchFundDetailForPk(code);
      } catch (error) {
        return null;
      }
    })
  );
};

const callPkSummaryLLM = async (payload: FundPkSummaryRequest): Promise<string> => {
  const left = payload.leftFund;
  const right = payload.rightFund;

  const leftReturn = formatPercent(left.oneYearReturn);
  const rightReturn = formatPercent(right.oneYearReturn);
  const leftSharpe = left.sharpeRatio.toFixed(2);
  const rightSharpe = right.sharpeRatio.toFixed(2);
  const leftMdd = formatPercent(left.maxDrawdown);
  const rightMdd = formatPercent(right.maxDrawdown);

  return `
<strong>一、收益表现对比</strong><br/>
- 基金 A（${left.code} · ${left.name}）近一年收益率约为 <strong>${leftReturn}</strong>，基金 B（${right.code} · ${right.name}）近一年收益率约为 <strong>${rightReturn}</strong>。<br/>
- 在当前数据视角下，二者的收益弹性存在差异，建议结合持有周期做动态跟踪。<br/><br/>

<strong>二、风险特征与回撤对比</strong><br/>
- 从夏普比率看：基金 A 约为 <strong>${leftSharpe}</strong>，基金 B 约为 <strong>${rightSharpe}</strong>，数值越高通常意味着单位风险下收益效率更高。<br/>
- 从历史最大回撤看：基金 A 约为 <strong>${leftMdd}</strong>，基金 B 约为 <strong>${rightMdd}</strong>，回撤绝对值越大代表波动风险可能更强。<br/>
- 可将“收益能力”和“回撤承受能力”一起考虑，避免只看单一维度。<br/><br/>

<strong>三、适配人群与配置建议（研究参考）</strong><br/>
- 若偏好更高收益弹性且能承受阶段性回撤，可提高收益优势一侧权重；<br/>
- 若更关注波动控制与持仓稳定，可优先考虑风险调整后表现更优的一侧；<br/>
- 更稳妥的做法是两者搭配，并通过仓位管理降低单一风格暴露。<br/><br/>

以上内容用于基金对比研究参考，不构成任何投资建议。
  `.trim();
};

let fetchBothDebounceTimer: number | undefined;

const debouncedHandleFetchBoth = () => {
  if (fetchBothDebounceTimer) {
    clearTimeout(fetchBothDebounceTimer);
  }

  fetchBothDebounceTimer = window.setTimeout(() => {
    if (isFetchingBoth.value) return;
    void handleFetchBoth();
  }, 300);
};

const handleFetchBoth = async () => {
  const [left, right] = pkFundCodes.value;

  if (!left || !right) {
    ElMessage.warning('请先输入左侧和右侧基金代码');
    return;
  }

  isFetchingBoth.value = true;
  leftLoading.value = true;
  rightLoading.value = true;
  leftError.value = '';
  rightError.value = '';

  try {
    const [leftResult, rightResult] = await fetchPkFundsData([left, right]);

    leftFundDetail.value = leftResult;
    rightFundDetail.value = rightResult;

    leftLoading.value = false;
    rightLoading.value = false;

    if (!leftResult) {
      leftError.value = `基金 A（${left}）加载失败`;
    }
    if (!rightResult) {
      rightError.value = `基金 B（${right}）加载失败`;
    }

    if (!leftResult && !rightResult) {
      ElMessage.error('两只基金加载均失败，请检查代码或稍后重试');
      return;
    }

    if (!leftResult || !rightResult) {
      ElMessage.warning('部分基金加载失败，已展示可用基金数据');
      return;
    }

    ElMessage.success('基金 PK 数据加载完成');
  } catch {
    leftFundDetail.value = null;
    rightFundDetail.value = null;
    leftError.value = '加载基金 A 数据失败';
    rightError.value = '加载基金 B 数据失败';
    ElMessage.error('基金 PK 数据请求异常，请稍后重试');
  } finally {
    leftLoading.value = false;
    rightLoading.value = false;
    isFetchingBoth.value = false;
  }
};

const handleRunPkSummary = async () => {
  if (!pkReady.value || !leftFundDetail.value || !rightFundDetail.value) {
    ElMessage.warning('请先成功加载两只基金的数据');
    return;
  }

  pkSummaryLoading.value = true;
  pkSummaryError.value = '';
  pkSummaryContent.value = 'AI 正在对两只基金进行多维度对比分析，请稍候...';

  try {
    const payload: FundPkSummaryRequest = {
      leftFund: leftFundDetail.value.baseInfo,
      rightFund: rightFundDetail.value.baseInfo
    };

    const summary = await callPkSummaryLLM(payload);
    pkSummaryContent.value = summary;
  } catch {
    pkSummaryError.value = '生成 AI 对比总结时出现异常，请稍后重试。';
  } finally {
    pkSummaryLoading.value = false;
  }
};

const formattedPkSummary = computed(() => {
  return pkSummaryContent.value
    .replace(/\n/g, '<br/>')
    .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
});

onMounted(() => {
  void handleFetchBoth();
});

onBeforeUnmount(() => {
  if (fetchBothDebounceTimer) {
    clearTimeout(fetchBothDebounceTimer);
  }
});
</script>

<style scoped>
.fund-pk-page {
  min-height: 100%;
  padding: 16px 32px 24px;
  box-sizing: border-box;
  background: radial-gradient(circle at top left, #0b1635 0, #050816 45%, #020617 100%);
  color: #e5edff;
}

.pk-main {
  padding: 0;
}

.pk-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 12px 16px;
  border-radius: 12px;
  background: radial-gradient(circle at top left, rgba(37, 99, 235, 0.25), transparent 55%),
    rgba(15, 23, 42, 0.85);
  border: 1px solid rgba(148, 163, 184, 0.35);
  box-shadow: 0 18px 40px rgba(0, 0, 0, 0.35);
}

.pk-input-group {
  display: flex;
  flex: 1;
  gap: 8px;
}

.pk-input {
  max-width: 320px;
}

.pk-input-label {
  font-size: 13px;
  color: #9ca3af;
  padding: 0 4px;
}

.pk-actions {
  display: flex;
  gap: 8px;
}

.pk-btn {
  min-width: 120px;
}

.pk-content {
  margin-top: 14px;
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.pk-row {
  margin: 0;
}

.pk-side {
  display: flex;
}

.pk-side-card {
  width: 100%;
  border-radius: 14px;
  background: radial-gradient(circle at top left, rgba(37, 99, 235, 0.18), transparent 50%),
    rgba(15, 23, 42, 0.96);
  border: 1px solid rgba(148, 163, 184, 0.3);
  color: #e5edff;
  box-shadow: 0 14px 35px rgba(15, 23, 42, 0.75);
}

.pk-side-card :deep(.el-card__header),
.pk-chart-card :deep(.el-card__header),
.pk-ai-card :deep(.el-card__header) {
  padding: 12px 16px;
  border-bottom: 1px solid rgba(51, 65, 85, 0.8);
  background: linear-gradient(90deg, rgba(15, 23, 42, 0.9), rgba(15, 23, 42, 0.6));
}

.pk-side-card :deep(.el-card__body),
.pk-chart-card :deep(.el-card__body),
.pk-ai-card :deep(.el-card__body) {
  padding: 14px 16px 16px;
}

.card-header {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 8px;
  font-size: 14px;
  font-weight: 600;
  color: #e5edff;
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

.pk-descriptions-wrapper {
  margin-top: 4px;
}

.pk-descriptions {
  --el-fill-color-blank: rgba(15, 23, 42, 0.92);
  --el-fill-color-light: rgba(15, 23, 42, 0.92);
  --el-border-color-lighter: rgba(51, 65, 85, 0.85);
  --el-text-color-primary: #e5edff;
  --el-text-color-regular: #9ca3af;
}

.pk-descriptions :deep(.el-descriptions__label) {
  font-size: 12px;
  color: #9ca3af;
}

.pk-descriptions :deep(.el-descriptions__content) {
  font-size: 13px;
  color: #e5edff;
}

/* 修复：暗色卡片下 el-descriptions bordered 单元格白底突兀 */
.pk-descriptions :deep(.el-descriptions__body),
.pk-descriptions :deep(.el-descriptions__cell),
.pk-descriptions :deep(.el-descriptions__label),
.pk-descriptions :deep(.el-descriptions__content) {
  background-color: transparent !important;
}

.pk-descriptions :deep(.el-descriptions__cell) {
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

.pk-placeholder {
  font-size: 13px;
  color: #9ca3af;
  line-height: 1.7;
}

.hint {
  font-size: 12px;
  color: #6b7280;
  margin-top: 4px;
}

.pk-loading {
  font-size: 13px;
  color: #cbd5f5;
}

/* 深色骨架屏（提升 UI 质感，避免“太白”突兀） */
.pk-loading :deep(.el-skeleton__item) {
  background-color: rgba(148, 163, 184, 0.12) !important;
  border-radius: 6px;
}

.pk-loading :deep(.el-skeleton__item::after) {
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

.pk-error {
  font-size: 13px;
  color: #fecaca;
}

.pk-chart-card {
  border-radius: 14px;
  background: radial-gradient(circle at top left, rgba(37, 99, 235, 0.18), transparent 50%),
    rgba(15, 23, 42, 0.96);
  border: 1px solid rgba(148, 163, 184, 0.3);
  color: #e5edff;
  box-shadow: 0 14px 35px rgba(15, 23, 42, 0.75);
}

.chart-wrapper {
  position: relative;
  width: 100%;
}

.pk-chart {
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

.pk-ai-card {
  border-radius: 14px;
  background: radial-gradient(circle at top left, rgba(37, 99, 235, 0.18), transparent 50%),
    rgba(15, 23, 42, 0.96);
  border: 1px solid rgba(148, 163, 184, 0.3);
  color: #e5edff;
  box-shadow: 0 14px 35px rgba(15, 23, 42, 0.75);
}

.pk-ai-body {
  min-height: 140px;
}

.pk-ai-content {
  font-size: 12px;
  line-height: 1.7;
  color: #d1d5db;
}

/* Element Plus 主题适配 */
.pk-toolbar :deep(.el-input__inner) {
  background-color: rgba(15, 23, 42, 0.9);
  border-color: rgba(55, 65, 81, 0.9);
  color: #e5edff;
}

.pk-toolbar :deep(.el-input-group__prepend) {
  background-color: rgba(15, 23, 42, 0.9);
  border-color: rgba(55, 65, 81, 0.9);
  color: #9ca3af;
}

.pk-toolbar :deep(.el-input__inner::placeholder) {
  color: #6b7280;
}

::deep(.el-button--primary) {
  --el-button-bg-color: #2563eb;
  --el-button-border-color: #2563eb;
}

::deep(.el-button--success) {
  --el-button-bg-color: #16a34a;
  --el-button-border-color: #16a34a;
}

/* PK Room overflow & dark table hardening */
.fund-pk-page,
.fund-pk-page *,
.fund-pk-page *::before,
.fund-pk-page *::after {
  box-sizing: border-box;
}

.fund-pk-page {
  width: 100%;
  max-width: 100%;
  overflow-x: hidden;
}

.pk-main,
.pk-toolbar,
.pk-input-group,
.pk-content,
.pk-row,
.pk-side,
.pk-side-card,
.pk-chart-card,
.pk-ai-card,
.chart-wrapper {
  width: 100%;
  min-width: 0;
}

.pk-chart-card :deep(.el-card__body) {
  overflow-x: auto;
}

.pk-comparison-table {
  min-width: 520px;
  --el-table-bg-color: rgba(30, 34, 45, 0.9);
  --el-table-tr-bg-color: rgba(30, 34, 45, 0.9);
  --el-fill-color-blank: rgba(30, 34, 45, 0.9);
  --el-bg-color: rgba(30, 34, 45, 0.9);
  --el-table-border-color: rgba(71, 85, 105, 0.58);
  --el-table-header-bg-color: rgba(15, 23, 42, 0.95);
  --el-table-header-text-color: #e0e0e0;
  --el-text-color-regular: #e0e0e0;
  --el-text-color-primary: #e0e0e0;
}

.pk-comparison-table :deep(.el-table),
.pk-comparison-table :deep(.el-table__inner-wrapper),
.pk-comparison-table :deep(.el-table__header-wrapper),
.pk-comparison-table :deep(.el-table__body-wrapper),
.pk-comparison-table :deep(th.el-table__cell),
.pk-comparison-table :deep(td.el-table__cell) {
  background-color: rgba(30, 34, 45, 0.9) !important;
  color: #e0e0e0 !important;
  border-color: rgba(71, 85, 105, 0.55) !important;
}

.pk-comparison-table :deep(.el-table__inner-wrapper::before) {
  background-color: rgba(71, 85, 105, 0.55) !important;
}
</style>

