<template>
  <!--
    通用“净值/趋势折线图”渲染组件
    - 通过 props 提供 x 轴日期与一/多条 series
    - 需要 Area 渐变时，只需在 series 中开启 areaGradient
  -->
  <div class="fund-trend-chart-wrap" :style="chartStyle">
    <div ref="chartEl" class="fund-trend-chart" />
    <div v-if="isEmpty" class="fund-trend-empty">暂无数据</div>
  </div>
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

const normalizedDates = computed(() => {
  if (!Array.isArray(props.dates)) {
    return [];
  }

  return props.dates.reduce<string[]>((list, item) => {
    const value = typeof item === 'string' ? item.trim() : '';
    if (!value) {
      return list;
    }
    list.push(value);
    return list;
  }, []);
});

const normalizedSeries = computed<TrendSeries[]>(() => {
  if (!Array.isArray(props.series) || props.series.length === 0) {
    return [];
  }

  return props.series.reduce<TrendSeries[]>((list, seriesItem) => {
    if (!seriesItem || typeof seriesItem !== 'object') {
      return list;
    }

    const name = typeof seriesItem.name === 'string' ? seriesItem.name.trim() : '';
    const color = typeof seriesItem.color === 'string' ? seriesItem.color : '#3B82F6';
    const values = Array.isArray(seriesItem.values)
      ? seriesItem.values.reduce<Array<number | null>>((valueList, value) => {
          if (typeof value === 'number' && Number.isFinite(value)) {
            valueList.push(value);
            return valueList;
          }

          valueList.push(null);
          return valueList;
        }, [])
      : [];

    if (!name || values.length === 0) {
      return list;
    }

    list.push({
      name,
      color,
      values,
      areaGradient: seriesItem.areaGradient
    });
    return list;
  }, []);
});

const hasValidSeries = computed(() => {
  return normalizedSeries.value.some(
    (seriesItem) => Array.isArray(seriesItem.values)
      && seriesItem.values.some((value) => typeof value === 'number' && Number.isFinite(value))
  );
});

const isEmpty = computed(() => normalizedDates.value.length === 0 || !hasValidSeries.value);

const buildAxisLabel = (value: string) => {
  if (typeof value !== 'string') {
    return '';
  }

  return value.length >= 10 ? value.slice(5) : value;
};

const isChartUnavailable = () => {
  return !chartInstance.value || chartInstance.value.isDisposed();
};

const clearChartSafely = () => {
  if (isChartUnavailable()) {
    return;
  }

  chartInstance.value.clear();
};

const buildOption = (): echarts.EChartsOption => {
  const safeOptionSeries = normalizedSeries.value.reduce<Array<{
    name: string;
    type: 'line';
    smooth: true;
    showSymbol: false;
    data: Array<number | null>;
    lineStyle: { width: number; color: string };
    areaGradient?: TrendSeries['areaGradient'];
  }>>((list, seriesItem) => {
    const safeValues = Array.isArray(seriesItem.values)
      ? seriesItem.values.reduce<Array<number | null>>((valueList, value) => {
          if (typeof value === 'number' && Number.isFinite(value)) {
            valueList.push(value);
            return valueList;
          }

          valueList.push(null);
          return valueList;
        }, [])
      : [];

    if (
      safeValues.length === 0
      || !safeValues.some((value) => typeof value === 'number' && Number.isFinite(value))
    ) {
      return list;
    }

    list.push({
      name: seriesItem.name,
      type: 'line',
      smooth: true,
      showSymbol: false,
      data: safeValues,
      lineStyle: { width: 2, color: seriesItem.color },
      areaGradient: seriesItem.areaGradient
    });
    return list;
  }, []);

  return {
    backgroundColor: 'transparent',
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'cross' },
      backgroundColor: 'rgba(13, 23, 43, 0.9)',
      borderWidth: 0,
      textStyle: { color: '#E5EDFF' }
    },
    legend:
      safeOptionSeries.length > 1
        ? {
            data: safeOptionSeries.map((seriesItem) => seriesItem.name),
            textStyle: { color: '#cbd5f5' }
          }
        : undefined,
    grid: { left: 40, right: 20, top: 40, bottom: 40 },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: normalizedDates.value,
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
    series: safeOptionSeries.map((seriesItem) => {
      const base: echarts.SeriesOption = {
        name: seriesItem.name,
        type: 'line',
        smooth: true,
        showSymbol: false,
        data: seriesItem.data,
        lineStyle: seriesItem.lineStyle
      };

      if (seriesItem.areaGradient) {
        (base as any).areaStyle = {
          color: new (echarts as any).graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: seriesItem.areaGradient.top },
            { offset: 1, color: seriesItem.areaGradient.bottom }
          ])
        };
      }

      return base;
    })
  };
};

const initChart = () => {
  if (!chartEl.value) {
    return;
  }

  if (chartInstance.value && !chartInstance.value.isDisposed()) {
    chartInstance.value.dispose();
  }

  chartInstance.value = echarts.init(chartEl.value);
  renderChartSafely();
};

const renderChartSafely = () => {
  if (isChartUnavailable()) {
    return;
  }

  if (!Array.isArray(props.series) || props.series.length === 0 || isEmpty.value) {
    clearChartSafely();
    return;
  }

  try {
    const option = buildOption();
    const optionSeries = Array.isArray(option.series)
      ? option.series.filter(
          (seriesItem): seriesItem is echarts.SeriesOption => !!seriesItem && typeof seriesItem === 'object'
        )
      : [];

    if (
      optionSeries.length === 0
      || optionSeries.some((seriesItem) => !('type' in seriesItem) || !seriesItem.type)
    ) {
      clearChartSafely();
      return;
    }

    clearChartSafely();
    if (isChartUnavailable()) {
      return;
    }

    chartInstance.value.setOption(option, true);
  } catch {
    clearChartSafely();
  }
};

const resizeChart = () => {
  if (isChartUnavailable()) {
    return;
  }

  chartInstance.value.resize();
};

const disposeChart = () => {
  window.removeEventListener('resize', resizeChart);
  if (chartInstance.value && !chartInstance.value.isDisposed()) {
    chartInstance.value.dispose();
  }
  chartInstance.value = null;
};

onMounted(() => {
  initChart();
  window.addEventListener('resize', resizeChart);
});

watch(
  () => [props.dates, props.series],
  () => {
    if (isChartUnavailable()) {
      return;
    }

    renderChartSafely();
  },
  { deep: true }
);

onBeforeUnmount(() => {
  disposeChart();
});
</script>

<style scoped>
.fund-trend-chart-wrap {
  position: relative;
  width: 100%;
}

.fund-trend-chart {
  width: 100%;
  height: 100%;
}

.fund-trend-empty {
  position: absolute;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  color: #94a3b8;
  border-radius: 8px;
  background: rgba(15, 23, 42, 0.18);
}
</style>
