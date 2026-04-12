from pathlib import Path

p = Path(r'e:\cursor\workspace_test\src\views\FundPkRoomPage.vue')
text = p.read_text(encoding='utf-8')
start = text.index('<script setup lang="ts">')
end = text.index('</script>') + len('</script>')
new = '''<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, ref } from 'vue';
import { marked } from 'marked';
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
interface FundNavSeriesPoint { date: string; value: number; }
interface FundHistoryPayload { dates: string[]; values: number[]; }
interface FundInfoApiData {
  code?: string; name?: string; nav?: number; oneYearReturn?: number;
  sharpeRatio?: number; maxDrawdown?: number; history?: FundHistoryPayload | null;
}
interface FundInfoApiResponse { code: number; msg: string; data?: FundInfoApiData; }
interface FundDetailForPk { baseInfo: FundPerformanceMetrics; navSeries: FundNavSeriesPoint[]; }
interface ChatMessage { id: number; role: 'user' | 'ai'; content: string; pending?: boolean; streaming?: boolean; }

marked.setOptions({ breaks: true, gfm: true });
const escapeHtml = (content: string) => String(content || '')
  .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
  .replace(/"/g, '&quot;').replace(/'/g, '&#39;');
const renderMarkdown = (content: string) => {
  const normalized = String(content || '').trim();
  return normalized ? (marked.parse(escapeHtml(normalized)) as string) : '';
};
const getPendingMessageText = (message: ChatMessage) => {
  if (!message.pending) return message.content;
  const normalized = String(message.content || '').trim();
  return normalized || 'AI 裁判正在深度审阅两位选手的表现...';
};
const getMessageHtml = (message: ChatMessage) => renderMarkdown(getPendingMessageText(message));

const leftCode = ref('');
const rightCode = ref('');
const isFetchingBoth = ref(false);
const leftFundDetail = ref<FundDetailForPk | null>(null);
const rightFundDetail = ref<FundDetailForPk | null>(null);
const leftLoading = ref(false);
const rightLoading = ref(false);
const leftError = ref('');
const rightError = ref('');
const pkSummaryLoading = ref(false);
const pkChatMessages = ref<ChatMessage[]>([]);
const pkChatInput = ref('');
const isPkChatSubmitting = ref(false);
const pkChatStreamRef = ref<HTMLDivElement | null>(null);
let fetchBothDebounceTimer: number | undefined;
let pkChatId = 1;

const pkChatPlaceholder = computed(() => '例如：如果我是偏稳健投资者，这两只基金谁更值得长期定投？');
const pkFundCodes = computed(() => [leftCode.value.trim(), rightCode.value.trim()]);
const pkReady = computed(() => !!leftFundDetail.value && !!rightFundDetail.value && !leftError.value && !rightError.value);
const pkJudgeBusy = computed(() => pkSummaryLoading.value || isPkChatSubmitting.value);
const formatPercent = (v: number) => `${(v * 100).toFixed(2)}%`;

const pkComparisonRows = computed(() => {
  const left = leftFundDetail.value?.baseInfo;
  const right = rightFundDetail.value?.baseInfo;
  return [
    { metric: '基金名称', left: left?.name ?? '--', right: right?.name ?? '--' },
    { metric: '基金代码', left: left?.code ?? '--', right: right?.code ?? '--' },
    { metric: '当前单位净值', left: left ? left.nav.toFixed(4) : '--', right: right ? right.nav.toFixed(4) : '--' },
    { metric: '近一年收益率', left: left ? formatPercent(left.oneYearReturn) : '--', right: right ? formatPercent(right.oneYearReturn) : '--' },
    { metric: '夏普比率', left: left ? left.sharpeRatio.toFixed(2) : '--', right: right ? right.sharpeRatio.toFixed(2) : '--' },
    { metric: '最大回撤', left: left ? formatPercent(left.maxDrawdown) : '--', right: right ? formatPercent(right.maxDrawdown) : '--' }
  ];
});

const pkChartData = computed(() => {
  const details = [leftFundDetail.value, rightFundDetail.value].filter((detail): detail is FundDetailForPk => !!detail && detail.navSeries.length > 0);
  if (!details.length) return { dates: [] as string[], series: [] as Array<{ name: string; color: string; values: Array<number | null> }> };
  const toTimestamp = (date: string) => { const t = Date.parse(date); return Number.isNaN(t) ? Number.MAX_SAFE_INTEGER : t; };
  const dates = Array.from(new Set(details.flatMap((detail) => detail.navSeries.map((point) => point.date)))).sort((a, b) => {
    const diff = toTimestamp(a) - toTimestamp(b); return diff !== 0 ? diff : a.localeCompare(b);
  });
  const colors = ['#3B82F6', '#F97316'];
  const series = details.map((detail, index) => {
    const valueMap = new Map(detail.navSeries.map((point) => [point.date, point.value]));
    return { name: `${detail.baseInfo.code} · ${detail.baseInfo.name}`, color: colors[index % colors.length], values: dates.map((date) => {
      const value = valueMap.get(date); return Number.isFinite(value) ? Number(value) : null;
    }) };
  });
  return { dates, series };
});
const hasPkNavSeries = computed(() => pkChartData.value.series.length > 0);
const pkChartDates = computed(() => pkChartData.value.dates);
const pkChartSeries = computed(() => pkChartData.value.series);

const scrollChatToBottom = async () => {
  await nextTick();
  const el = pkChatStreamRef.value;
  if (el) el.scrollTop = el.scrollHeight;
};

const buildNavSeriesFromHistory = (history: FundHistoryPayload | null | undefined): FundNavSeriesPoint[] => {
  if (!history || !Array.isArray(history.dates) || !Array.isArray(history.values)) return [];
  if (!history.dates.length || history.dates.length !== history.values.length) return [];
  return history.dates.reduce<FundNavSeriesPoint[]>((series, date, index) => {
    const normalizedDate = String(date).trim();
    const normalizedValue = Number(history.values[index]);
    if (!normalizedDate || !Number.isFinite(normalizedValue)) return series;
    series.push({ date: normalizedDate, value: normalizedValue });
    return series;
  }, []);
};

const fetchFundDetailForPk = async (rawCode: string): Promise<FundDetailForPk> => {
  const code = rawCode.trim();
  if (!code) throw new Error('基金代码为空');
  const response = await fetch(`http://127.0.0.1:5000/api/fund/info/${code}`);
  if (!response.ok) throw new Error(`HTTP ${response.status}`);
  const result = await response.json() as FundInfoApiResponse;
  if (result.code !== 200 || !result.data) throw new Error(result.msg || '接口返回异常');
  return {
    baseInfo: {
      code: String(result.data.code ?? code),
      name: String(result.data.name ?? `基金${code}`),
      nav: Number(result.data.nav ?? 0),
      oneYearReturn: Number(result.data.oneYearReturn ?? 0),
      sharpeRatio: Number(result.data.sharpeRatio ?? 0),
      maxDrawdown: Number(result.data.maxDrawdown ?? 0)
    },
    navSeries: buildNavSeriesFromHistory(result.data.history)
  };
};
const fetchPkFundsData = async (codes: string[]) => Promise.all(codes.map(async (code) => {
  try { return await fetchFundDetailForPk(code); } catch { return null; }
}));

const debouncedHandleFetchBoth = () => {
  if (fetchBothDebounceTimer) clearTimeout(fetchBothDebounceTimer);
  fetchBothDebounceTimer = window.setTimeout(() => {
    if (isFetchingBoth.value) return;
    void handleFetchBoth();
  }, 300);
};

const handleFetchBoth = async () => {
  const [left, right] = pkFundCodes.value;
  if (!left || !right) return ElMessage.warning('请先输入左侧和右侧基金代码');
  isFetchingBoth.value = true; leftLoading.value = true; rightLoading.value = true;
  leftError.value = ''; rightError.value = ''; pkChatMessages.value = []; pkChatInput.value = '';
  try {
    const [leftResult, rightResult] = await fetchPkFundsData([left, right]);
    leftFundDetail.value = leftResult; rightFundDetail.value = rightResult;
    if (!leftResult) leftError.value = `基金 A（${left}）加载失败`;
    if (!rightResult) rightError.value = `基金 B（${right}）加载失败`;
    if (!leftResult && !rightResult) return ElMessage.error('两只基金加载均失败，请检查代码或稍后重试');
    if (!leftResult || !rightResult) return ElMessage.warning('部分基金加载失败，已展示可用基金数据');
    ElMessage.success('基金 PK 数据加载完成');
  } catch {
    leftFundDetail.value = null; rightFundDetail.value = null;
    leftError.value = '加载基金 A 数据失败'; rightError.value = '加载基金 B 数据失败';
    ElMessage.error('基金 PK 数据请求异常，请稍后重试');
  } finally {
    leftLoading.value = false; rightLoading.value = false; isFetchingBoth.value = false;
  }
};

const appendStreamChunkToMessage = (messageId: number, chunk: string) => {
  const safeChunk = String(chunk || '');
  if (!safeChunk) return;
  const targetMessage = pkChatMessages.value.find((item) => item.id === messageId);
  if (!targetMessage) return;
  targetMessage.content += safeChunk;
};
const finalizeStreamingMessage = (messageId: number, fallbackContent: string) => {
  const targetMessage = pkChatMessages.value.find((item) => item.id === messageId);
  if (!targetMessage) return;
  targetMessage.pending = false; targetMessage.streaming = false;
  targetMessage.content = targetMessage.content.trim() || fallbackContent;
};
const consumeChatStream = async (response: Response, pendingId: number) => {
  if (!response.body) throw new Error('响应流为空');
  const reader = response.body.getReader();
  const decoder = new TextDecoder('utf-8');
  let buffer = '';
  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });
    const lines = buffer.split('\n');
    buffer = lines.pop() ?? '';
    for (const rawLine of lines) {
      const line = rawLine.trim();
      if (!line || !line.startsWith('data: ')) continue;
      const payload = line.slice(6);
      if (!payload || payload === '[DONE]') continue;
      try {
        const parsed = JSON.parse(payload) as { chunk?: unknown };
        const chunk = typeof parsed.chunk === 'string' ? parsed.chunk : '';
        appendStreamChunkToMessage(pendingId, chunk);
        await scrollChatToBottom();
      } catch {}
    }
  }
};
const buildCompareChatPayload = (message: string, excludedIds: number[] = []) => {
  const [fundCodeA, fundCodeB] = pkFundCodes.value;
  const excludedSet = new Set(excludedIds);
  return {
    fundCodeA, fundCodeB,
    history: pkChatMessages.value.filter((item) => !item.pending && !excludedSet.has(item.id)).map((item) => ({ role: item.role === 'ai' ? 'assistant' : 'user', content: item.content })),
    message
  };
};
const requestPkJudge = async (message: string, includeUserMessage: boolean) => {
  const normalizedMessage = String(message || '').trim();
  if (!normalizedMessage || !pkReady.value || pkJudgeBusy.value) return;
  let userMessageId: number | null = null;
  if (includeUserMessage) {
    userMessageId = pkChatId++;
    pkChatMessages.value.push({ id: userMessageId, role: 'user', content: normalizedMessage });
  }
  const pendingId = pkChatId++;
  pkChatMessages.value.push({ id: pendingId, role: 'ai', content: '', pending: true, streaming: true });
  if (includeUserMessage) isPkChatSubmitting.value = true; else pkSummaryLoading.value = true;
  await scrollChatToBottom();
  try {
    const response = await fetch('http://127.0.0.1:5000/api/fund/compare-chat', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(buildCompareChatPayload(normalizedMessage, userMessageId === null ? [] : [userMessageId]))
    });
    if (!response.ok) throw new Error('HTTP 请求失败');
    await consumeChatStream(response, pendingId);
    finalizeStreamingMessage(pendingId, 'AI 裁判当前未返回有效内容，请稍后再试。');
  } catch {
    finalizeStreamingMessage(pendingId, 'AI 裁判服务暂时不可用，请稍后再试。');
    ElMessage.error(includeUserMessage ? '裁判追问失败，请稍后重试' : 'AI 裁判启动失败，请稍后重试');
  } finally {
    isPkChatSubmitting.value = false; pkSummaryLoading.value = false; await scrollChatToBottom();
  }
};
const handleSendPKMessage = async () => {
  const message = pkChatInput.value.trim();
  if (!message) return;
  pkChatInput.value = '';
  await requestPkJudge(message, true);
};
const handleRunPkSummary = async () => {
  if (!pkReady.value) return ElMessage.warning('请先成功加载两只基金的数据');
  pkChatMessages.value = [];
  await requestPkJudge('请基于这两只基金的数据，输出首次三段式对决报告。', false);
};

onBeforeUnmount(() => {
  if (fetchBothDebounceTimer) clearTimeout(fetchBothDebounceTimer);
});
</script>'''
p.write_text(text[:start] + new + text[end:], encoding='utf-8')
print('ok')
