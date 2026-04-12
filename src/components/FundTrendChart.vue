<template>
  <!--
    通用“净值/趋势折线图”渲染组件
    - 通过 props 提供 x 轴日期与一/多条 series
    - 需要 Area 渐变时，只需在 series 中开启 areaGradient
  -->
  <div ref="chartEl" class="fund-trend-chart" :style="chartStyle" />
</template>

<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue';
import * as echarts from 'echarts';

export interface TrendSeries {
  name: string;
  color: string;
  values: Array<number | null>;
  /**
   * 是否渲染半透明面积渐变（用于“单线净值走势图”的金融风格）
   */
  areaGradient?: {
    top: string;
    bottom: string;
  };
}

const props = defineProps<{
  dates: string[];
  series: TrendSeries[];
  height?: string | number;
}>();

const chartEl = ref<HTMLDivElement | null>(null);
const chartInstance = ref<echarts.ECharts | null>(null);

const chartStyle = computed(() => {
  const height = props.height ?? '100%';
  return typeof height === 'number'
    ? { height: `${height}px`, width: '100%' }
    : { height, width: '100%' };
});

const buildAxisLabel = (value: string) => {
  if (typeof value !== 'string') {
    return '';
  }

  return value.length >= 10 ? value.slice(5) : value;
};

const buildOption = (): echarts.EChartsOption => {
  const dates = Array.isArray(props.dates) ? props.dates : [];
  const normalizedSeries = Array.isArray(props.series)
    ? props.series
        .filter((seriesItem): seriesItem is TrendSeries => Boolean(seriesItem && seriesItem.name))
        .map((seriesItem) => ({
          ...seriesItem,
          values: Array.isArray(seriesItem.values)
            ? seriesItem.values.map((value) => (Number.isFinite(value) ? Number(value) : null))
            : []
        }))
    : [];

  return {
    // 关键：避免暗色背景下 ECharts Canvas 默认白底突兀
    backgroundColor: 'transparent',
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'cross' },
      backgroundColor: 'rgba(13, 23, 43, 0.9)',
      borderWidth: 0,
      textStyle: { color: '#E5EDFF' }
    },
    // 单线图通常不需要 legend；多线图（PK）需要
    legend:
      normalizedSeries.length > 1
        ? {
            data: normalizedSeries.map((s) => s.name),
            textStyle: { color: '#cbd5f5' }
          }
        : undefined,
    grid: { left: 40, right: 20, top: 40, bottom: 40 },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: dates,
      axisLine: { lineStyle: { color: '#A0B4D8' } },
      axisLabel: {
        color: '#8C9BC5',
        hideOverlap: true,
        interval: 'auto',
        formatter: buildAxisLabel
      },
      axisTick: { show: false }
    },
    yAxis: {
      type: 'value',
      scale: true,
      axisLine: { show: false },
      axisLabel: { color: '#8C9BC5' },
      splitLine: {
        lineStyle: { color: '#E1E6F6', type: 'dashed' }
      }
    },
    series: normalizedSeries.map((s) => {
      const base: echarts.SeriesOption = {
        name: s.name,
        type: 'line',
        smooth: true,
        showSymbol: false,
        data: s.values,
        lineStyle: { width: 2, color: s.color }
      };

      if (s.areaGradient) {
        (base as any).areaStyle = {
          color: new (echarts as any).graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: s.areaGradient.top },
            { offset: 1, color: s.areaGradient.bottom }
          ])
        };
      }

      return base;
    })
  };
};

const initChart = () => {
  if (!chartEl.value) return;
  chartInstance.value = echarts.init(chartEl.value);
  renderChartSafely();
};

const renderChartSafely = () => {
  if (!chartInstance.value) return;

  const dates = Array.isArray(props.dates) ? props.dates : [];
  const hasValidSeries = Array.isArray(props.series)
    && props.series.some(
      (seriesItem) => Array.isArray(seriesItem?.values)
        && seriesItem.values.some((value) => Number.isFinite(value))
    );

  if (dates.length === 0 || !hasValidSeries) {
    chartInstance.value.clear();
    return;
  }

  try {
    chartInstance.value.setOption(buildOption(), true);
  } catch {
    chartInstance.value.clear();
  }
};

const resizeChart = () => {
  chartInstance.value?.resize();
};

const disposeChart = () => {
  window.removeEventListener('resize', resizeChart);
  if (chartInstance.value) {
    chartInstance.value.dispose();
    chartInstance.value = null;
  }
};

onMounted(() => {
  initChart();
  window.addEventListener('resize', resizeChart);
});

watch(
  () => [props.dates, props.series],
  () => {
    renderChartSafely();
  },
  { deep: true }
);

onBeforeUnmount(() => {
  disposeChart();
});
</script>

<style scoped>
.fund-trend-chart {
  width: 100%;
}
</style>
