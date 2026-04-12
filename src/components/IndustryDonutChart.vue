<template>
  <div class="industry-donut-wrap">
    <div ref="chartEl" class="industry-donut" :style="chartStyle" />
    <div v-if="isEmpty" class="industry-empty">{{ emptyText }}</div>
  </div>
</template>

<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue';
import * as echarts from 'echarts';

interface IndustryDistributionItem {
  name?: unknown;
  value?: unknown;
}

const props = defineProps<{
  data: IndustryDistributionItem[];
  height?: string | number;
  emptyText?: string;
}>();

const chartEl = ref<HTMLDivElement | null>(null);
const chartInstance = ref<echarts.ECharts | null>(null);

const chartStyle = computed(() => {
  const height = props.height ?? 220;
  return typeof height === 'number'
    ? { height: `${height}px`, width: '100%' }
    : { height, width: '100%' };
});

const safeSeriesData = computed(() => {
  if (!Array.isArray(props.data)) {
    return [];
  }

  return props.data.reduce<Array<{ name: string; value: number }>>((list, item) => {
    if (!item || typeof item !== 'object') {
      return list;
    }

    const name = typeof item.name === 'string' ? item.name.trim() : '';
    const value = Number(item.value);

    if (!name || !Number.isFinite(value) || value <= 0) {
      return list;
    }

    list.push({ name, value });
    return list;
  }, []);
});

const isEmpty = computed(() => safeSeriesData.value.length === 0);
const emptyText = computed(() => props.emptyText || '暂无数据');

const clearChartSafely = () => {
  chartInstance.value?.clear();
};

const buildOption = (): echarts.EChartsOption => {
  const safeOptionSeriesData = safeSeriesData.value.filter((item) => {
    return typeof item.name === 'string'
      && item.name.trim().length > 0
      && Number.isFinite(item.value)
      && item.value > 0;
  });
  const legendData = safeOptionSeriesData.slice(0, 5).map((item) => item.name);

  return {
    backgroundColor: 'transparent',
    color: ['#6C8CFF', '#9AD97B', '#FFC857', '#FF6B6B', '#7AD3FF', '#45C486'],
    tooltip: {
      trigger: 'item',
      formatter: '{b}<br/>{c}% ({d}%)',
      backgroundColor: 'rgba(13, 23, 43, 0.94)',
      borderWidth: 0,
      textStyle: { color: '#E5EDFF' }
    },
    legend: {
      type: 'plain',
      orient: 'vertical',
      right: '8%',
      top: 'middle',
      textStyle: { color: '#cbd5f5', fontSize: 11 },
      itemWidth: 10,
      itemHeight: 10,
      itemGap: 10,
      selectedMode: false,
      formatter: (name: string) => {
        return name.length > 8 ? `${name.slice(0, 8)}…` : name;
      },
      data: legendData
    },
    series: [
      {
        name: '行业分布',
        type: 'pie',
        radius: ['50%', '72%'],
        center: ['28%', '50%'],
        avoidLabelOverlap: true,
        minAngle: 4,
        itemStyle: {
          borderColor: 'rgba(15, 23, 42, 0.9)',
          borderWidth: 2
        },
        label: {
          show: true,
          position: 'inside',
          color: '#e5edff',
          fontSize: 10,
          formatter: ({ percent }) => `${Math.round(percent as number)}%`
        },
        labelLine: { show: false },
        emphasis: {
          scale: true,
          scaleSize: 6
        },
        data: safeOptionSeriesData
      }
    ]
  };
};

const updateChart = async () => {
  const instance = chartInstance.value;
  if (!instance) {
    return;
  }

  await nextTick();
  instance.resize();

  const hasValidInput = Array.isArray(props.data) && safeSeriesData.value.length > 0;
  if (!hasValidInput) {
    clearChartSafely();
    return;
  }

  try {
    const option = buildOption();
    const series = Array.isArray(option.series) ? option.series : [];
    const firstSeries = series[0] as { type?: unknown; data?: unknown[] } | undefined;

    if (series.length === 0 || !firstSeries?.type || !Array.isArray(firstSeries.data) || firstSeries.data.length === 0) {
      clearChartSafely();
      return;
    }

    clearChartSafely();
    instance.setOption(option, true);
  } catch {
    clearChartSafely();
  }
};

const initChart = async () => {
  if (!chartEl.value) {
    return;
  }

  await nextTick();

  if (chartInstance.value) {
    chartInstance.value.dispose();
  }

  chartInstance.value = echarts.init(chartEl.value);
  await updateChart();
};

const resizeChart = () => {
  chartInstance.value?.resize();
};

onMounted(async () => {
  await nextTick();
  await initChart();
  window.addEventListener('resize', resizeChart);
});

watch(
  () => props.data,
  async (nextData) => {
    await nextTick();

    const isValidArray = Array.isArray(nextData);
    const hasValidItems = isValidArray && safeSeriesData.value.length > 0;

    if (!chartInstance.value && chartEl.value) {
      await initChart();
      return;
    }

    if (!isValidArray || !hasValidItems) {
      clearChartSafely();
      return;
    }

    await updateChart();
  },
  { deep: true }
);

onBeforeUnmount(() => {
  window.removeEventListener('resize', resizeChart);
  chartInstance.value?.dispose();
  chartInstance.value = null;
});
</script>

<style scoped>
.industry-donut-wrap {
  position: relative;
  width: 100%;
  height: 100%;
  min-width: 0;
  min-height: 0;
}

.industry-donut {
  width: 100%;
  height: 100%;
  min-width: 100%;
  min-height: 100%;
}

.industry-empty {
  position: absolute;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  text-align: center;
  font-size: 12px;
  color: #94a3b8;
  border-radius: 8px;
  background: rgba(15, 23, 42, 0.28);
}
</style>
