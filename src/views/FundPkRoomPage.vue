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
            @click="handleFetchBoth"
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
        <el-row :gutter="16" class="pk-row">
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
                正在加载基金 A 数据...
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
                  当前为前端 Mock 示例，数据不代表真实市场情况。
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
                正在加载基金 B 数据...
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
                  当前为前端 Mock 示例，数据不代表真实市场情况。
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
            <div
              ref="pkChartRef"
              class="pk-chart"
            ></div>
            <div v-if="!hasBothNavSeries" class="chart-mask">
              <p>等待两只基金的净值数据加载完成</p>
              <p class="hint">在顶部输入基金代码并点击「获取数据」后，将自动渲染净值对比曲线。</p>
            </div>
          </div>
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
  ref,
  watch
} from 'vue';
import { ElMessage } from 'element-plus';
import * as echarts from 'echarts';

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

interface FundDetailForPk {
  baseInfo: FundPerformanceMetrics;
  navSeries: FundNavSeriesPoint[];
}

interface FundPkSummaryRequest {
  leftFund: FundPerformanceMetrics;
  rightFund: FundPerformanceMetrics;
}

const leftCode = ref('000001');
const rightCode = ref('000002');

const isFetchingBoth = ref(false);

const leftFundDetail = ref<FundDetailForPk | null>(null);
const rightFundDetail = ref<FundDetailForPk | null>(null);

const leftLoading = ref(false);
const rightLoading = ref(false);
const leftError = ref('');
const rightError = ref('');

const pkSummaryContent = ref(
  '请先完成两只基金的数据加载，然后点击上方「AI 对比总结」，系统会生成一段客观的优劣势对比分析（示例文案，不构成投资建议）。'
);
const pkSummaryLoading = ref(false);
const pkSummaryError = ref('');

const pkReady = computed(
  () => !!leftFundDetail.value && !!rightFundDetail.value && !leftError.value && !rightError.value
);

const hasBothNavSeries = computed(() => {
  return (
    !!leftFundDetail.value &&
    !!rightFundDetail.value &&
    leftFundDetail.value.navSeries.length > 0 &&
    rightFundDetail.value.navSeries.length > 0
  );
});

// ECharts 相关
const pkChartRef = ref<HTMLDivElement | null>(null);
const pkChartInstance = ref<echarts.ECharts | null>(null);

const resizePkChart = () => {
  if (pkChartInstance.value) {
    pkChartInstance.value.resize();
  }
};

const getPkChartOption = (
  leftSeries: FundNavSeriesPoint[],
  rightSeries: FundNavSeriesPoint[],
  leftLabel: string,
  rightLabel: string
): echarts.EChartsOption => {
  const dates = leftSeries.map((p) => p.date);

  return {
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'cross'
      }
    },
    legend: {
      data: [leftLabel, rightLabel],
      textStyle: {
        color: '#cbd5f5'
      }
    },
    grid: {
      left: 40,
      right: 20,
      top: 40,
      bottom: 40
    },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: dates,
      axisLine: {
        lineStyle: {
          color: '#A0B4D8'
        }
      },
      axisLabel: {
        color: '#8C9BC5'
      },
      axisTick: {
        show: false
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
        name: leftLabel,
        type: 'line',
        smooth: true,
        showSymbol: false,
        data: leftSeries.map((p) => p.value),
        lineStyle: {
          width: 2,
          color: '#3B82F6'
        }
      },
      {
        name: rightLabel,
        type: 'line',
        smooth: true,
        showSymbol: false,
        data: rightSeries.map((p) => p.value),
        lineStyle: {
          width: 2,
          color: '#F97316'
        }
      }
    ]
  };
};

const initPkChart = () => {
  if (!pkChartRef.value) return;
  pkChartInstance.value = echarts.init(pkChartRef.value);

  if (hasBothNavSeries.value && leftFundDetail.value && rightFundDetail.value) {
    const option = getPkChartOption(
      leftFundDetail.value.navSeries,
      rightFundDetail.value.navSeries,
      `${leftFundDetail.value.baseInfo.code} · ${leftFundDetail.value.baseInfo.name}`,
      `${rightFundDetail.value.baseInfo.code} · ${rightFundDetail.value.baseInfo.name}`
    );
    pkChartInstance.value.setOption(option);
  }

  window.addEventListener('resize', resizePkChart);
};

const disposePkChart = () => {
  window.removeEventListener('resize', resizePkChart);
  if (pkChartInstance.value) {
    pkChartInstance.value.dispose();
    pkChartInstance.value = null;
  }
};

// 工具函数
const formatPercent = (v: number) => `${(v * 100).toFixed(2)}%`;

const generateMockNavData = (): FundNavSeriesPoint[] => {
  const points: FundNavSeriesPoint[] = [];
  const now = new Date();
  const weeks = 24;
  let value = 1.2;

  for (let i = weeks - 1; i >= 0; i--) {
    const d = new Date(now);
    d.setDate(d.getDate() - i * 7);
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

const mockFundPerformance = (code: string): FundPerformanceMetrics => {
  // 根据代码简单扰动部分指标，便于对比
  const baseSeed = Number(code.replace(/\D/g, '').slice(-2)) || 1;
  const factor = (baseSeed % 7) / 100;

  const nav = 1.1 + factor;
  const oneYearReturn = 0.12 + factor * 2 - 0.03;
  const sharpeRatio = 1.1 + factor * 4;
  const maxDrawdown = -0.18 + factor * 0.4 - 0.1;

  return {
    code,
    name: `示例成长混合 ${code}`,
    nav: parseFloat(nav.toFixed(4)),
    oneYearReturn: parseFloat(oneYearReturn.toFixed(4)),
    sharpeRatio: parseFloat(sharpeRatio.toFixed(2)),
    maxDrawdown: parseFloat(maxDrawdown.toFixed(4))
  };
};

const fetchFundDetailForPk = async (code: string): Promise<FundDetailForPk> => {
  // 未来可替换为真实 API 调用
  const trimmed = code.trim();
  const baseInfo = mockFundPerformance(trimmed || '000000');
  const navSeries = generateMockNavData();

  return {
    baseInfo,
    navSeries
  };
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
- 在历史模拟数据下，二者的收益水平存在一定差异，但都属于权益偏好的产品区间，仅代表示例数据，不代表真实市场情况。<br/><br/>

<strong>二、风险特征与回撤对比</strong><br/>
- 从夏普比率看：基金 A 约为 <strong>${leftSharpe}</strong>，基金 B 约为 <strong>${rightSharpe}</strong>，数值越高通常意味着单位风险下获取收益的能力越强。<br/>
- 从历史最大回撤看：基金 A 约为 <strong>${leftMdd}</strong>，基金 B 约为 <strong>${rightMdd}</strong>，回撤绝对值越大，说明极端行情下净值波动可能越剧烈。<br/>
- 综合来看，两只基金在风险收益匹配程度上各有优势，仍需结合持有期限与个人风险承受能力综合判断。<br/><br/>

<strong>三、适配人群与配置建议（模型示例结论）</strong><br/>
- 若投资者更看重收益弹性并能接受阶段性较大回撤，可适当提高在收益表现更突出的基金中的配置比例；<br/>
- 若更关注净值平滑与回撤控制，可优先考虑夏普比率更高、历史回撤控制相对更温和的一侧作为核心持仓；<br/>
- 更稳妥的做法是将两只基金作为同一风格篮子中的不同组件，结合债券/货币类产品进行分散配置，避免单只产品过度集中。<br/><br/>

以上分析基于 Mock 指标生成，仅为演示用的客观对比示例，不构成任何实质性投资建议，真实投资决策仍需结合最新市场环境与个人情况。
  `.trim();
};

// 行为逻辑
const handleFetchBoth = async () => {
  if (!leftCode.value.trim() || !rightCode.value.trim()) {
    ElMessage.warning('请先输入左侧和右侧基金代码');
    return;
  }

  isFetchingBoth.value = true;
  leftLoading.value = true;
  rightLoading.value = true;
  leftError.value = '';
  rightError.value = '';

  try {
    const [leftResult, rightResult] = await Promise.allSettled([
      fetchFundDetailForPk(leftCode.value),
      fetchFundDetailForPk(rightCode.value)
    ]);

    if (leftResult.status === 'fulfilled') {
      leftFundDetail.value = leftResult.value;
      leftLoading.value = false;
    } else {
      leftFundDetail.value = null;
      leftLoading.value = false;
      leftError.value = '加载基金 A 数据失败（Mock 示例）';
    }

    if (rightResult.status === 'fulfilled') {
      rightFundDetail.value = rightResult.value;
      rightLoading.value = false;
    } else {
      rightFundDetail.value = null;
      rightLoading.value = false;
      rightError.value = '加载基金 B 数据失败（Mock 示例）';
    }

    if (!leftError.value && !rightError.value) {
      ElMessage.success('两只基金数据已加载（前端 Mock 示例）');
    }
  } finally {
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
  } catch (error) {
    pkSummaryError.value = '生成 AI 对比总结时出现异常（Mock 示例），请稍后重试。';
  } finally {
    pkSummaryLoading.value = false;
  }
};

const formattedPkSummary = computed(() => {
  return pkSummaryContent.value
    .replace(/\n/g, '<br/>')
    .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
});

// 监听净值数据变化，更新图表
watch(
  () => [leftFundDetail.value, rightFundDetail.value] as const,
  (val) => {
    const [left, right] = val;
    if (!pkChartInstance.value || !left || !right) return;
    if (!left.navSeries.length || !right.navSeries.length) return;

    const option = getPkChartOption(
      left.navSeries,
      right.navSeries,
      `${left.baseInfo.code} · ${left.baseInfo.name}`,
      `${right.baseInfo.code} · ${right.baseInfo.name}`
    );
    pkChartInstance.value.setOption(option, true);
  },
  { deep: true }
);

onMounted(() => {
  initPkChart();
});

onBeforeUnmount(() => {
  disposePkChart();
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
</style>

