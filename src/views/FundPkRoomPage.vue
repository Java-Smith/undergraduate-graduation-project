<template>
  <el-container class="fund-pk-page">
    <el-main class="pk-main">
      <section class="page-hero">
        <div>
          <p class="page-eyebrow">基金 PK 室</p>
          <h1 class="page-title">双基金同场对决与 AI 裁判流式判词</h1>
        </div>
        <p class="page-summary">
          输入两只基金代码后，左侧查看核心指标与净值对比，右侧唤醒 AI
          裁判输出三段式对决报告并支持继续追问。
        </p>
      </section>

      <section class="pk-command-deck">
        <div class="pk-command-grid">
          <article class="pk-command-card pk-command-card-a">
            <div class="pk-command-head">
              <div class="pk-command-meta">
                <p class="pk-command-kicker">蓝方席位</p>
                <h3>基金 A</h3>
                <span class="pk-command-hint">输入基金代码，锁定左侧选手</span>
              </div>
              <WatchlistStar
                :fund-code="leftFundDetail?.baseInfo.code || leftCode"
                :fund-name="
                  leftFundDetail?.baseInfo.name || `基金${leftCode.trim()}`
                "
              />
            </div>
            <el-input
              v-model="leftCode"
              placeholder="左侧基金代码，如：000001"
              class="pk-input pk-input-a"
              clearable
              @keyup.enter="debouncedHandleFetchBoth"
            />
          </article>

          <article class="pk-control-tower">
            <div class="pk-control-core">
              <span class="pk-control-badge">FUND DUEL</span>
              <div class="pk-control-vs">VS</div>
              <p class="pk-control-copy">
                先完成双基金数据获取，再唤醒 AI 裁判输出首轮判词。
              </p>
            </div>
            <div class="pk-actions">
              <el-button
                type="primary"
                :loading="isFetchingBoth"
                class="pk-btn pk-btn-primary"
                @click="debouncedHandleFetchBoth"
                >获取对战数据</el-button
              >
              <el-button
                type="success"
                :disabled="!pkReady || pkJudgeBusy"
                :loading="pkSummaryLoading"
                class="pk-btn pk-awaken-btn"
                @click="handleRunPkSummary"
                >唤醒 AI 裁判</el-button
              >
            </div>
          </article>

          <article class="pk-command-card pk-command-card-b">
            <div class="pk-command-head">
              <div class="pk-command-meta">
                <p class="pk-command-kicker">橙方席位</p>
                <h3>基金 B</h3>
                <span class="pk-command-hint">输入基金代码，锁定右侧选手</span>
              </div>
              <WatchlistStar
                :fund-code="rightFundDetail?.baseInfo.code || rightCode"
                :fund-name="
                  rightFundDetail?.baseInfo.name || `基金${rightCode.trim()}`
                "
              />
            </div>
            <el-input
              v-model="rightCode"
              placeholder="右侧基金代码，如：000002"
              class="pk-input pk-input-b"
              clearable
              @keyup.enter="debouncedHandleFetchBoth"
            />
          </article>
        </div>
      </section>

      <div class="content-row-wrapper">
        <div
          class="content-grid"
          :class="{ 'is-resizing': isDragging }"
          :style="{
            gridTemplateColumns: `minmax(0, calc(${leftPanelWidth}% - 8px)) 12px minmax(0, 1fr)`,
          }"
        >
          <section class="left-panel">
            <div class="pk-row">
              <el-card class="pk-side-card pk-side-card-a" shadow="hover">
                <template #header>
                  <div class="card-header">
                    <div class="pk-card-header-main">
                      <span class="side-title side-title-a">基金 A 概况</span>
                      <span v-if="leftFundDetail" class="card-header-tag">
                        {{ leftFundDetail.baseInfo.code }} ·
                        {{ leftFundDetail.baseInfo.name }}
                      </span>
                      <span
                        v-else
                        class="card-header-tag placeholder compact-placeholder"
                      >
                        等待加载左侧基金数据
                      </span>
                    </div>
                    <WatchlistStar
                      v-if="leftFundDetail"
                      :fund-code="leftFundDetail.baseInfo.code"
                      :fund-name="leftFundDetail.baseInfo.name"
                    />
                  </div>
                </template>

                <div v-if="leftLoading" class="pk-loading-shell">
                  <el-skeleton :rows="4" animated class="pk-card-skeleton" />
                </div>
                <div v-else-if="leftError" class="pk-error">
                  {{ leftError }}
                </div>
                <div
                  v-else-if="leftFundDetail"
                  class="pk-overview-panel pk-overview-panel-a"
                >
                  <div class="pk-overview-hero">
                    <div>
                      <p class="pk-overview-caption">核心净值锚点</p>
                      <div class="pk-overview-primary">
                        {{ leftFundDetail.baseInfo.nav.toFixed(4) }}
                      </div>
                    </div>
                    <div
                      :class="[
                        'pk-trend-pill',
                        leftFundDetail.baseInfo.oneYearReturn >= 0
                          ? 'is-positive'
                          : 'is-negative',
                      ]"
                    >
                      {{ formatPercent(leftFundDetail.baseInfo.oneYearReturn) }}
                    </div>
                  </div>
                  <div class="pk-meta-strip">
                    <div class="pk-meta-item">
                      <span class="pk-meta-label">基金代码</span>
                      <span class="pk-meta-value">{{
                        leftFundDetail.baseInfo.code
                      }}</span>
                    </div>
                    <div class="pk-meta-item pk-meta-item-name">
                      <span class="pk-meta-label">基金名称</span>
                      <span class="pk-meta-value">{{
                        leftFundDetail.baseInfo.name
                      }}</span>
                    </div>
                  </div>
                  <div class="pk-metric-grid">
                    <div class="pk-metric-card">
                      <span class="pk-metric-label">{{ leftFundDetail.baseInfo.metricWindow.label }}收益率</span>
                      <strong
                        :class="[
                          'pk-metric-value',
                          leftFundDetail.baseInfo.oneYearReturn >= 0
                            ? 'is-positive'
                            : 'is-negative',
                        ]"
                        >{{
                          formatPercent(leftFundDetail.baseInfo.oneYearReturn)
                        }}</strong
                      >
                    </div>
                    <div class="pk-metric-card">
                      <span class="pk-metric-label">{{ leftFundDetail.baseInfo.metricWindow.label }}夏普比率</span>
                      <strong class="pk-metric-value">{{
                        leftFundDetail.baseInfo.sharpeRatio.toFixed(2)
                      }}</strong>
                    </div>
                    <div class="pk-metric-card">
                      <span class="pk-metric-label">{{ leftFundDetail.baseInfo.metricWindow.label }}最大回撤</span>
                      <strong class="pk-metric-value is-negative">{{
                        formatDrawdownPercent(leftFundDetail.baseInfo.maxDrawdown)
                      }}</strong>
                    </div>
                  </div>
                </div>
                <div v-else class="pk-placeholder pk-card-empty">
                  等待输入基金 A 代码
                </div>
              </el-card>

              <el-card class="pk-side-card pk-side-card-b" shadow="hover">
                <template #header>
                  <div class="card-header">
                    <div class="pk-card-header-main">
                      <span class="side-title side-title-b">基金 B 概况</span>
                      <span v-if="rightFundDetail" class="card-header-tag">
                        {{ rightFundDetail.baseInfo.code }} ·
                        {{ rightFundDetail.baseInfo.name }}
                      </span>
                      <span
                        v-else
                        class="card-header-tag placeholder compact-placeholder"
                      >
                        等待加载右侧基金数据
                      </span>
                    </div>
                    <WatchlistStar
                      v-if="rightFundDetail"
                      :fund-code="rightFundDetail.baseInfo.code"
                      :fund-name="rightFundDetail.baseInfo.name"
                    />
                  </div>
                </template>

                <div v-if="rightLoading" class="pk-loading-shell">
                  <el-skeleton :rows="4" animated class="pk-card-skeleton" />
                </div>
                <div v-else-if="rightError" class="pk-error">
                  {{ rightError }}
                </div>
                <div
                  v-else-if="rightFundDetail"
                  class="pk-overview-panel pk-overview-panel-b"
                >
                  <div class="pk-overview-hero">
                    <div>
                      <p class="pk-overview-caption">核心净值锚点</p>
                      <div class="pk-overview-primary">
                        {{ rightFundDetail.baseInfo.nav.toFixed(4) }}
                      </div>
                    </div>
                    <div
                      :class="[
                        'pk-trend-pill',
                        rightFundDetail.baseInfo.oneYearReturn >= 0
                          ? 'is-positive'
                          : 'is-negative',
                      ]"
                    >
                      {{
                        formatPercent(rightFundDetail.baseInfo.oneYearReturn)
                      }}
                    </div>
                  </div>
                  <div class="pk-meta-strip">
                    <div class="pk-meta-item">
                      <span class="pk-meta-label">基金代码</span>
                      <span class="pk-meta-value">{{
                        rightFundDetail.baseInfo.code
                      }}</span>
                    </div>
                    <div class="pk-meta-item pk-meta-item-name">
                      <span class="pk-meta-label">基金名称</span>
                      <span class="pk-meta-value">{{
                        rightFundDetail.baseInfo.name
                      }}</span>
                    </div>
                  </div>
                  <div class="pk-metric-grid">
                    <div class="pk-metric-card">
                      <span class="pk-metric-label">{{ rightFundDetail.baseInfo.metricWindow.label }}收益率</span>
                      <strong
                        :class="[
                          'pk-metric-value',
                          rightFundDetail.baseInfo.oneYearReturn >= 0
                            ? 'is-positive'
                            : 'is-negative',
                        ]"
                        >{{
                          formatPercent(rightFundDetail.baseInfo.oneYearReturn)
                        }}</strong
                      >
                    </div>
                    <div class="pk-metric-card">
                      <span class="pk-metric-label">{{ rightFundDetail.baseInfo.metricWindow.label }}夏普比率</span>
                      <strong class="pk-metric-value">{{
                        rightFundDetail.baseInfo.sharpeRatio.toFixed(2)
                      }}</strong>
                    </div>
                    <div class="pk-metric-card">
                      <span class="pk-metric-label">{{ rightFundDetail.baseInfo.metricWindow.label }}最大回撤</span>
                      <strong class="pk-metric-value is-negative">{{
                        formatDrawdownPercent(rightFundDetail.baseInfo.maxDrawdown)
                      }}</strong>
                    </div>
                  </div>
                </div>
                <div v-else class="pk-placeholder pk-card-empty">
                  等待输入基金 B 代码
                </div>
              </el-card>
            </div>

            <el-card
              class="pk-chart-card"
              shadow="hover"
              v-loading="isFetchingBoth"
              element-loading-background="rgba(15, 23, 42, 0.8)"
            >
              <template #header>
                <div class="card-header">
                  <span>近 6 个月单位净值对比</span>
                  <span class="card-header-sub">双线对比 · 一眼看出谁更稳</span>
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
                </div>
              </div>
            </el-card>
          </section>

          <div
            class="resize-handle"
            @mousedown.prevent="startDrag"
            :class="{ 'is-dragging': isDragging }"
          ></div>

          <section class="right-panel">
            <el-card class="ai-card" shadow="hover">
              <template #header>
                <div class="card-header">
                  <span>AI 裁判对话面板</span>
                  <span class="card-header-sub">
                    {{
                      pkChatMessages.length > 0
                        ? "支持继续追问"
                        : "先获取数据，再唤醒 AI 裁判"
                    }}
                  </span>
                </div>
              </template>

              <div class="ai-panel">
                <div ref="pkChatStreamRef" class="chat-stream">
                  <div
                    v-for="msg in pkChatMessages"
                    :key="msg.id"
                    class="chat-message-row"
                    :class="[
                      msg.role,
                      {
                        'is-diagnosis':
                          msg.role === 'ai' && msg.id === pkChatMessages[0]?.id,
                      },
                    ]"
                  >
                    <div v-if="msg.role === 'ai'" class="avatar">
                      <span>AI</span>
                    </div>
                    <div
                      class="message-bubble"
                      :class="{
                        pending: msg.pending,
                        streaming: msg.streaming,
                      }"
                    >
                      <div
                        v-if="
                          msg.role === 'ai' && msg.id === pkChatMessages[0]?.id
                        "
                        class="message-title"
                      >
                        AI 裁判首轮判词
                      </div>
                      <div
                        class="message-content"
                        v-html="getMessageHtml(msg)"
                      />
                    </div>
                    <div v-if="msg.role === 'user'" class="avatar user">
                      <span>我</span>
                    </div>
                  </div>
                  <div
                    v-if="pkChatMessages.length === 0"
                    class="chat-empty pk-chat-empty"
                  >
                    等待唤醒 AI 裁判
                  </div>
                </div>

                <div class="chat-toolbar">
                  <div class="chat-toolbar-note">
                    已进入对决状态，可继续向 AI 裁判追问细节。
                  </div>
                  <el-button
                    type="success"
                    class="chat-awaken-btn"
                    :disabled="!pkReady || pkJudgeBusy"
                    :loading="pkSummaryLoading"
                    @click="handleRunPkSummary"
                    >唤醒 AI 裁判对决</el-button
                  >
                </div>

                <div class="chat-input-row">
                  <el-input
                    v-model="pkChatInput"
                    type="textarea"
                    :autosize="{ minRows: 1, maxRows: 3 }"
                    :disabled="!pkReady"
                    placeholder="继续追问，例如：谁更适合长期定投？"
                    @keydown.enter.exact.prevent="handleSendPKMessage"
                  />
                  <el-button
                    type="primary"
                    :loading="isPkChatSubmitting"
                    :disabled="!pkReady || !pkChatInput.trim() || pkJudgeBusy"
                    @click="handleSendPKMessage"
                    >发送</el-button
                  >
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
import { computed, onBeforeUnmount, ref } from "vue";
import { marked } from "marked";
import { ElMessage } from "element-plus";
import FundTrendChart from "../components/FundTrendChart.vue";
import WatchlistStar from "../components/WatchlistStar.vue";
import {
  useSmartChat,
  type SmartChatMessage,
} from "../composables/useSmartChat";

interface FundHistoryPayload {
  dates: string[];
  values: number[];
}
interface MetricWindowPayload {
  type: string;
  label: string;
  startDate: string;
  endDate: string;
  tradingDays: number;
  source?: string;
  sourceLabel?: string;
  isFallbackToInception: boolean;
}
interface FundInfoApiData {
  code?: string;
  name?: string;
  nav?: number;
  oneYearReturn?: number;
  sharpeRatio?: number;
  maxDrawdown?: number;
  metricWindow?: Partial<MetricWindowPayload> | null;
  history?: FundHistoryPayload | null;
}
interface FundInfoApiResponse {
  code: number;
  msg: string;
  data?: FundInfoApiData;
}
interface FundDetailForPk {
  baseInfo: {
    code: string;
    name: string;
    nav: number;
    oneYearReturn: number;
    sharpeRatio: number;
    maxDrawdown: number;
    metricWindow: MetricWindowPayload;
  };
  navSeries: Array<{ date: string; value: number }>;
}

marked.setOptions({ breaks: true, gfm: true });
const getMessageHtml = (message: SmartChatMessage) => {
  const content =
    message.pending && !String(message.content || "").trim()
      ? "AI 裁判正在深度审阅两位选手的表现..."
      : message.content;
  return String(content || "").trim()
    ? (marked.parse(String(content)) as string)
    : "";
};

const leftCode = ref("");
const rightCode = ref("");
const isFetchingBoth = ref(false);
const leftFundDetail = ref<FundDetailForPk | null>(null);
const rightFundDetail = ref<FundDetailForPk | null>(null);
const leftError = ref("");
const rightError = ref("");
const pkSummaryLoading = ref(false);
const pkChatInput = ref("");
const {
  chatMessages: pkChatMessages,
  isStreaming: isPkChatSubmitting,
  chatStreamRef: pkChatStreamRef,
  sendMessage: sendPkChatMessage,
  resetMessages: resetPkChatMessages,
} = useSmartChat();
const leftPanelWidth = ref(60);
const isDragging = ref(false);
let fetchBothDebounceTimer: number | undefined;

const leftLoading = computed(
  () => isFetchingBoth.value && !leftFundDetail.value && !leftError.value,
);
const rightLoading = computed(
  () => isFetchingBoth.value && !rightFundDetail.value && !rightError.value,
);
const hasPkNavSeries = computed(() => pkChartSeries.value.length > 0);
const pkReady = computed(
  () =>
    !!leftFundDetail.value &&
    !!rightFundDetail.value &&
    !leftError.value &&
    !rightError.value,
);
const pkJudgeBusy = computed(
  () => pkSummaryLoading.value || isPkChatSubmitting.value,
);
const formatPercent = (v: number) => `${(v * 100).toFixed(2)}%`;
const formatDrawdownPercent = (v: number) => `${(Math.abs(v) * 100).toFixed(2)}%`;

const pkChartData = computed(() => {
  const details = [leftFundDetail.value, rightFundDetail.value].filter(
    (d): d is FundDetailForPk => !!d && d.navSeries.length > 0,
  );
  if (!details.length)
    return {
      dates: [] as string[],
      series: [] as Array<{
        name: string;
        color: string;
        values: Array<number | null>;
      }>,
    };
  const dates = Array.from(
    new Set(details.flatMap((d) => d.navSeries.map((p) => p.date))),
  ).sort((a, b) => a.localeCompare(b));
  const colors = ["#3B82F6", "#F97316"];
  return {
    dates,
    series: details.map((detail, index) => {
      const valueMap = new Map(detail.navSeries.map((p) => [p.date, p.value]));
      return {
        name: `${detail.baseInfo.code} · ${detail.baseInfo.name}`,
        color: colors[index % colors.length],
        values: dates.map((d) => valueMap.get(d) ?? null),
      };
    }),
  };
});
const pkChartDates = computed(() => pkChartData.value.dates);
const pkChartSeries = computed(() => pkChartData.value.series);

const buildNavSeriesFromHistory = (
  history: FundHistoryPayload | null | undefined,
) => {
  if (
    !history ||
    !Array.isArray(history.dates) ||
    !Array.isArray(history.values) ||
    history.dates.length !== history.values.length
  )
    return [];
  return history.dates.reduce<Array<{ date: string; value: number }>>(
    (series, date, index) => {
      const d = String(date).trim();
      const v = Number(history.values[index]);
      if (!d || !Number.isFinite(v)) return series;
      series.push({ date: d, value: v });
      return series;
    },
    [],
  );
};

const normalizeMetricWindowPayload = (
  payload: Partial<MetricWindowPayload> | null | undefined,
): MetricWindowPayload => {
  if (!payload || typeof payload !== "object") {
    return {
      type: "one_year",
      label: "近一年",
      startDate: "",
      endDate: "",
      tradingDays: 0,
      source: 'accumulated_nav',
      sourceLabel: '累计收益率/平台阶段涨幅口径',
      isFallbackToInception: false,
    };
  }

  const type = String(payload.type || "one_year").trim() || "one_year";
  const label = String(
    payload.label || (type === "since_inception" ? "成立以来" : "近一年"),
  ).trim();
  const tradingDays = Number(payload.tradingDays ?? 0);

  return {
    type,
    label: label || "近一年",
    startDate: String(payload.startDate || "").trim(),
    endDate: String(payload.endDate || "").trim(),
    tradingDays: Number.isFinite(tradingDays) ? Math.max(0, Math.trunc(tradingDays)) : 0,
    source: String(payload.source || 'accumulated_nav').trim() || 'accumulated_nav',
    sourceLabel: String(payload.sourceLabel || '累计收益率/平台阶段涨幅口径').trim() || '累计收益率/平台阶段涨幅口径',
    isFallbackToInception: Boolean(payload.isFallbackToInception),
  };
};

const fetchFundDetailForPk = async (
  rawCode: string,
): Promise<FundDetailForPk> => {
  const code = rawCode.trim();
  const response = await fetch(`http://127.0.0.1:5000/api/fund/info/${code}`);
  if (!response.ok) throw new Error(`HTTP ${response.status}`);
  const result = (await response.json()) as FundInfoApiResponse;
  if (result.code !== 200 || !result.data)
    throw new Error(result.msg || "接口返回异常");
  return {
    baseInfo: {
      code: String(result.data.code ?? code),
      name: String(result.data.name ?? `基金${code}`),
      nav: Number(result.data.nav ?? 0),
      oneYearReturn: Number(result.data.oneYearReturn ?? 0),
      sharpeRatio: Number(result.data.sharpeRatio ?? 0),
      maxDrawdown: Number(result.data.maxDrawdown ?? 0),
      metricWindow: normalizeMetricWindowPayload(result.data.metricWindow),
    },
    navSeries: buildNavSeriesFromHistory(result.data.history),
  };
};

const debouncedHandleFetchBoth = () => {
  if (fetchBothDebounceTimer) clearTimeout(fetchBothDebounceTimer);
  fetchBothDebounceTimer = window.setTimeout(() => {
    if (!isFetchingBoth.value) void handleFetchBoth();
  }, 300);
};

const handleFetchBoth = async () => {
  if (!leftCode.value.trim() || !rightCode.value.trim())
    return ElMessage.warning("请先输入两只基金代码");
  isFetchingBoth.value = true;
  leftError.value = "";
  rightError.value = "";
  resetPkChatMessages();
  try {
    const [left, right] = await Promise.allSettled([
      fetchFundDetailForPk(leftCode.value),
      fetchFundDetailForPk(rightCode.value),
    ]);
    leftFundDetail.value = left.status === "fulfilled" ? left.value : null;
    rightFundDetail.value = right.status === "fulfilled" ? right.value : null;
    if (left.status === "rejected")
      leftError.value = `基金 A（${leftCode.value.trim()}）加载失败`;
    if (right.status === "rejected")
      rightError.value = `基金 B（${rightCode.value.trim()}）加载失败`;
  } finally {
    isFetchingBoth.value = false;
  }
};

const buildCompareChatPayload = (
  message: string,
  excludedIds: number[] = [],
) => ({
  fundCodeA: leftCode.value.trim(),
  fundCodeB: rightCode.value.trim(),
  history: pkChatMessages.value
    .filter((item) => !item.pending && !excludedIds.includes(item.id))
    .map((item) => ({
      role: item.role === "ai" ? "assistant" : "user",
      content: item.content,
    })),
  message,
});

const requestPkJudge = async (message: string, includeUserMessage: boolean) => {
  const normalizedMessage = String(message || "").trim();
  if (!normalizedMessage || !pkReady.value || pkJudgeBusy.value) return;
  if (!includeUserMessage) {
    resetPkChatMessages();
  }

  pkSummaryLoading.value = !includeUserMessage;
  await sendPkChatMessage({
    message: normalizedMessage,
    includeUserMessage,
    fallbackContent: "AI 裁判当前未返回有效内容，请稍后再试。",
    errorFallbackContent: "AI 裁判服务暂时不可用，请稍后再试。",
    createRequest: async ({ excludedMessageIds }) =>
      fetch("http://127.0.0.1:5000/api/fund/compare-chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(
          buildCompareChatPayload(normalizedMessage, excludedMessageIds),
        ),
      }),
    onFinally: () => {
      pkSummaryLoading.value = false;
    },
  });
};

const handleSendPKMessage = async () => {
  const message = pkChatInput.value.trim();
  if (!message) return;
  pkChatInput.value = "";
  await requestPkJudge(message, true);
};

const handleRunPkSummary = async () => {
  await requestPkJudge(
    "请基于这两只基金的数据，输出首次三段式对决报告。",
    false,
  );
};

const onDrag = (event: MouseEvent) => {
  const contentRow = document.querySelector(
    ".content-row-wrapper",
  ) as HTMLDivElement | null;
  if (!contentRow) return;
  const rect = contentRow.getBoundingClientRect();
  if (!rect.width) return;
  const relativeX = event.clientX - rect.left;
  const nextWidth = (relativeX / rect.width) * 100;
  leftPanelWidth.value = Math.min(75, Math.max(30, nextWidth));
};

const stopDrag = () => {
  isDragging.value = false;
  window.removeEventListener("mousemove", onDrag);
  window.removeEventListener("mouseup", stopDrag);
  document.body.style.userSelect = "";
  document.body.style.cursor = "";
};

const startDrag = () => {
  isDragging.value = true;
  document.body.style.userSelect = "none";
  document.body.style.cursor = "col-resize";
  window.addEventListener("mousemove", onDrag);
  window.addEventListener("mouseup", stopDrag);
};

onBeforeUnmount(() => {
  if (fetchBothDebounceTimer) clearTimeout(fetchBothDebounceTimer);
  stopDrag();
});
</script>

<style scoped>
.fund-pk-page {
  min-height: 100%;
  background: radial-gradient(
    circle at top left,
    #0b1635 0,
    #050816 45%,
    #020617 100%
  );
  color: #e5edff;
}

.pk-main {
  padding: 18px 32px 28px;
  display: flex;
  flex-direction: column;
  box-sizing: border-box;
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
  background:
    radial-gradient(
      circle at top left,
      rgba(37, 99, 235, 0.2),
      transparent 48%
    ),
    rgba(15, 23, 42, 0.78);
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
  max-width: 560px;
  margin: 0;
  font-size: 13px;
  line-height: 1.8;
  color: #9fb0d4;
}

.pk-command-deck {
  position: relative;
  margin-bottom: 14px;
  padding: 20px;
  border-radius: 24px;
  border: 1px solid rgba(148, 163, 184, 0.2);
  background:
    radial-gradient(
      circle at top center,
      rgba(99, 102, 241, 0.18),
      transparent 30%
    ),
    linear-gradient(135deg, rgba(11, 17, 35, 0.94), rgba(15, 23, 42, 0.9));
  box-shadow: 0 24px 70px rgba(2, 6, 23, 0.45);
  overflow: hidden;
}

.pk-command-grid {
  position: relative;
  z-index: 1;
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(240px, 0.8fr) minmax(0, 1fr);
  gap: 18px;
  align-items: stretch;
}

.pk-command-card,
.pk-control-tower {
  min-height: 148px;
  padding: 18px 18px 16px;
  border-radius: 20px;
  backdrop-filter: blur(18px);
}

.pk-command-card {
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  gap: 14px;
  border: 1px solid rgba(148, 163, 184, 0.16);
  background: linear-gradient(
    180deg,
    rgba(15, 23, 42, 0.92),
    rgba(10, 15, 31, 0.88)
  );
  box-shadow:
    inset 0 1px 0 rgba(255, 255, 255, 0.03),
    0 16px 38px rgba(2, 6, 23, 0.34);
}

.pk-command-card-a {
  border-color: rgba(96, 165, 250, 0.3);
  background:
    radial-gradient(
      circle at top left,
      rgba(37, 99, 235, 0.22),
      transparent 45%
    ),
    linear-gradient(180deg, rgba(15, 23, 42, 0.96), rgba(10, 15, 31, 0.92));
}

.pk-command-card-b {
  border-color: rgba(251, 146, 60, 0.28);
  background:
    radial-gradient(
      circle at top right,
      rgba(249, 115, 22, 0.2),
      transparent 45%
    ),
    linear-gradient(180deg, rgba(15, 23, 42, 0.96), rgba(10, 15, 31, 0.92));
}

.pk-command-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
}

.pk-command-meta {
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.pk-command-kicker {
  margin: 0;
  font-size: 11px;
  letter-spacing: 0.16em;
  text-transform: uppercase;
  color: #94a3b8;
}

.pk-command-head h3 {
  margin: 0;
  font-size: 24px;
  font-weight: 700;
  letter-spacing: 0.02em;
  color: #f8fbff;
}

.pk-command-hint {
  font-size: 13px;
  line-height: 1.6;
  color: #90a4c8;
}

.pk-control-tower {
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  gap: 14px;
  text-align: center;
  border: 1px solid rgba(148, 163, 184, 0.18);
  background:
    radial-gradient(
      circle at center,
      rgba(99, 102, 241, 0.18),
      transparent 48%
    ),
    linear-gradient(180deg, rgba(16, 24, 46, 0.96), rgba(8, 13, 29, 0.96));
  box-shadow:
    inset 0 1px 0 rgba(255, 255, 255, 0.04),
    0 20px 48px rgba(2, 6, 23, 0.4);
}

.pk-control-core {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
}

.pk-control-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 4px 10px;
  border-radius: 999px;
  border: 1px solid rgba(125, 211, 252, 0.35);
  background: rgba(37, 99, 235, 0.16);
  font-size: 11px;
  letter-spacing: 0.18em;
  color: #bae6fd;
}

.pk-control-vs {
  width: 76px;
  height: 76px;
  border-radius: 50%;
  display: grid;
  place-items: center;
  font-size: 24px;
  font-weight: 800;
  color: #f8fbff;
  background: radial-gradient(
    circle at 30% 30%,
    rgba(59, 130, 246, 0.95),
    rgba(79, 70, 229, 0.58) 45%,
    rgba(249, 115, 22, 0.55) 100%
  );
  box-shadow:
    0 0 0 10px rgba(37, 99, 235, 0.08),
    0 18px 34px rgba(37, 99, 235, 0.22);
}

.pk-control-copy {
  margin: 0;
  max-width: 240px;
  font-size: 12px;
  line-height: 1.75;
  color: #9fb0d4;
}

.pk-actions {
  display: grid;
  gap: 10px;
}

.pk-btn {
  min-width: 100%;
  min-height: 44px;
  border-radius: 14px;
  font-weight: 700;
  letter-spacing: 0.04em;
}

.content-row-wrapper {
  margin-top: 12px;
  min-height: 0;
}

.content-grid {
  min-height: calc(100vh - 250px);
  display: grid;
  gap: 16px;
  align-items: stretch;
}

.content-grid.is-resizing .left-panel,
.content-grid.is-resizing .right-panel {
  border-color: rgba(56, 189, 248, 0.3) !important;
  box-shadow: 0 0 15px rgba(56, 189, 248, 0.05);
  transition:
    border-color 0.2s ease,
    box-shadow 0.2s ease;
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
  content: "";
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
  transition:
    border-color 0.3s ease,
    box-shadow 0.3s ease;
}

.right-panel {
  position: relative;
}

.ai-card {
  position: absolute;
  inset: 0;
  display: flex;
  flex-direction: column;
}

.ai-card :deep(.el-card__body) {
  flex: 1;
  min-height: 0;
  display: flex;
  flex-direction: column;
}

.pk-row {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 14px;
}

.pk-side-card,
.pk-chart-card,
.ai-card {
  border-radius: 14px;
  background:
    radial-gradient(
      circle at top left,
      rgba(37, 99, 235, 0.18),
      transparent 50%
    ),
    rgba(15, 23, 42, 0.96);
  border: 1px solid rgba(148, 163, 184, 0.3);
  color: #e5edff;
  box-shadow: 0 14px 35px rgba(15, 23, 42, 0.75);
}

.pk-side-card-a {
  border-color: rgba(59, 130, 246, 0.34);
}

.pk-side-card-b {
  border-color: rgba(249, 115, 22, 0.34);
}

.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  font-size: 14px;
  font-weight: 600;
  color: #e5edff;
}

.pk-card-header-main {
  min-width: 0;
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}

.card-header-tag {
  font-size: 12px;
  color: #cbd5f5;
  padding: 2px 8px;
  border-radius: 999px;
  background: rgba(37, 99, 235, 0.18);
  border: 1px solid rgba(37, 99, 235, 0.4);
}

.compact-placeholder {
  max-width: 180px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.pk-loading-shell {
  height: 100%;
  min-height: 124px;
  display: flex;
  align-items: stretch;
}

.pk-card-skeleton {
  width: 100%;
  height: 100%;
}

.pk-overview-panel {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.pk-overview-hero {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
  padding: 16px 18px;
  border-radius: 18px;
  background: linear-gradient(
    135deg,
    rgba(255, 255, 255, 0.03),
    rgba(255, 255, 255, 0.01)
  );
  border: 1px solid rgba(148, 163, 184, 0.14);
}

.pk-overview-caption,
.pk-meta-label,
.pk-metric-label {
  font-size: 11px;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  color: #8ea3c7;
}

.pk-overview-primary,
.pk-metric-value {
  font-size: 24px;
  font-weight: 800;
  color: #f8fbff;
}

.pk-trend-pill {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 92px;
  padding: 8px 12px;
  border-radius: 999px;
  font-size: 14px;
  font-weight: 700;
}

.pk-trend-pill.is-positive,
.pk-metric-value.is-positive {
  color: #86efac;
}

.pk-trend-pill.is-negative,
.pk-metric-value.is-negative {
  color: #fda4af;
}

.pk-meta-strip,
.pk-metric-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
}

.pk-meta-item,
.pk-metric-card {
  padding: 12px 14px;
  border-radius: 16px;
  background: rgba(15, 23, 42, 0.5);
  border: 1px solid rgba(148, 163, 184, 0.12);
}

.pk-error {
  font-size: 13px;
  color: #fecaca;
}

.pk-placeholder,
.card-header-sub,
.chat-toolbar-note,
.pk-chat-empty {
  color: #94a3b8;
}

.chart-wrapper {
  position: relative;
  width: 100%;
}

.chart-mask {
  position: absolute;
  inset: 0;
  z-index: 2;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: radial-gradient(
    circle,
    rgba(15, 23, 42, 0.96),
    rgba(15, 23, 42, 0.96)
  );
  border-radius: 10px;
  border: 1px dashed rgba(148, 163, 184, 0.6);
  text-align: center;
  color: #9ca3af;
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
  overflow-y: auto;
  padding: 16px;
  border-radius: 12px;
  border: 1px solid rgba(51, 65, 85, 0.9);
  background:
    radial-gradient(
      circle at top left,
      rgba(59, 130, 246, 0.12),
      transparent 60%
    ),
    rgba(15, 23, 42, 0.94);
}

.chat-stream :deep(table) {
  width: 100%;
  border-collapse: collapse;
  margin: 16px 0;
  table-layout: fixed;
  border-radius: 8px;
  overflow: hidden;
}

.chat-stream :deep(th),
.chat-stream :deep(td) {
  border: 1px solid rgba(255, 255, 255, 0.1);
  padding: 12px;
  line-height: 1.6;
  text-align: left;
  vertical-align: top;
  word-wrap: break-word;
  white-space: normal;
}

.chat-stream :deep(th:first-child),
.chat-stream :deep(td:first-child) {
  width: 25%;
  color: #94a3b8;
  font-weight: 500;
}

.chat-stream :deep(th) {
  background-color: rgba(255, 255, 255, 0.05);
  color: #e2e8f0;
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

.chat-message-row {
  display: flex;
  margin-bottom: 10px;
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
}

.message-bubble {
  max-width: 92%;
  padding: 12px 12px;
  border-radius: 14px;
  line-height: 1.85;
  word-break: break-word;
}

.chat-message-row.ai .message-bubble {
  border-bottom-left-radius: 4px;
  background: rgba(15, 23, 42, 0.96);
  border: 1px solid rgba(55, 65, 81, 0.8);
}

.chat-message-row.user .message-bubble {
  border-bottom-right-radius: 4px;
  background: linear-gradient(135deg, #2563eb, #4f46e5);
  border: 1px solid rgba(191, 219, 254, 0.7);
}

.message-title {
  margin-bottom: 8px;
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: #93c5fd;
}

.message-content:deep(h2) {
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
  color: #f8fbff;
}

.message-bubble.pending {
  color: #bfdbfe;
  box-shadow: 0 0 24px rgba(37, 99, 235, 0.12);
}

.message-bubble.pending .message-content:deep(p:first-child)::before {
  content: "";
  display: inline-block;
  width: 8px;
  height: 8px;
  margin-right: 8px;
  border-radius: 999px;
  background: currentColor;
  animation: thinkingPulse 1.4s ease-in-out infinite;
}

.message-bubble.streaming .message-content::after {
  content: "|";
  display: inline-block;
  margin-left: 2px;
  color: #7dd3fc;
  animation: caretBlink 0.9s step-end infinite;
}

.chat-toolbar,
.chat-input-row {
  display: flex;
  gap: 8px;
}

.chat-toolbar {
  align-items: center;
  justify-content: space-between;
}

@keyframes thinkingPulse {
  0% {
    transform: scale(0.9);
    opacity: 0.45;
  }
  60% {
    transform: scale(1.15);
    opacity: 1;
  }
  100% {
    transform: scale(0.95);
    opacity: 0.6;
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

.pk-command-grid :deep(.el-input),
.chat-input-row :deep(.el-textarea) {
  width: 100%;
}

.pk-command-grid :deep(.el-input__wrapper),
.chat-input-row :deep(.el-textarea__inner) {
  background: rgba(15, 23, 42, 0.68) !important;
  color: #e5edff !important;
  box-shadow: 0 0 0 1px #334155 inset !important;
  border: none !important;
}

.pk-command-grid :deep(.el-input__wrapper) {
  min-height: 56px;
  padding: 0 18px;
  border-radius: 16px;
  transition:
    background 0.2s ease,
    box-shadow 0.2s ease,
    transform 0.2s ease;
}

.chat-input-row :deep(.el-textarea__inner) {
  min-height: 88px;
  padding: 12px 14px;
  border-radius: 14px;
  line-height: 1.7;
  resize: none;
  transition:
    background 0.2s ease,
    box-shadow 0.2s ease;
}

.pk-command-grid :deep(.el-input__wrapper:hover),
.pk-command-grid :deep(.el-input__wrapper.is-focus),
.chat-input-row :deep(.el-textarea__inner:hover),
.chat-input-row :deep(.el-textarea__inner:focus) {
  background: rgba(15, 23, 42, 0.86) !important;
  box-shadow:
    0 0 0 1px rgba(59, 130, 246, 0.72) inset,
    0 0 0 3px rgba(59, 130, 246, 0.12) !important;
}

.pk-command-grid :deep(.el-input__inner),
.chat-input-row :deep(.el-textarea__inner) {
  color: #e5edff !important;
  caret-color: #60a5fa;
}

.pk-command-grid :deep(.el-input__inner::placeholder),
.chat-input-row :deep(.el-textarea__inner::placeholder) {
  color: #94a3b8 !important;
}

.pk-command-grid :deep(.el-input__suffix-inner),
.pk-command-grid :deep(.el-input__prefix-inner),
.chat-input-row :deep(.el-input__suffix-inner),
.chat-input-row :deep(.el-input__prefix-inner) {
  color: #94a3b8;
}

@media (max-width: 1280px) {
  .pk-command-grid {
    grid-template-columns: 1fr;
  }

  .content-grid {
    grid-template-columns: 1fr !important;
  }

  .resize-handle {
    display: none;
  }
}

@media (max-width: 960px) {
  .page-hero {
    flex-direction: column;
    align-items: flex-start;
  }

  .pk-main {
    padding: 16px;
  }

  .pk-row {
    grid-template-columns: 1fr;
  }

  .pk-meta-strip,
  .pk-metric-grid,
  .chat-toolbar,
  .chat-input-row {
    grid-template-columns: 1fr;
    flex-direction: column;
  }
}
</style>
