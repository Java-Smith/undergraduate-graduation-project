<template>
  <div class="industry-donut-wrap">
    <div ref="chartEl" class="industry-donut" :style="chartStyle" />
    <div v-if="isEmpty" class="industry-empty">{{ emptyText }}</div>
  </div>
</template>

<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue';
import * as echarts from 'echarts';

interface IndustryDistributionItem {
  name: string;
  value: number;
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

const normalizedData = computed(() => {
  if (!Array.isArray(props.data)) return [];
  return props.data
    .map((item) => ({
      name: String(item?.name ?? '').trim(),
      value: Number(item?.value)
    }))
    .filter((item) => item.name && Number.isFinite(item.value) && item.value > 0);
});

const isEmpty = computed(() => normalizedData.value.length === 0);

const buildOption = (): echarts.EChartsOption => {
  return {
    backgroundColor: 'transparent',
    tooltip: {
      trigger: 'item',
      formatter: '{b}<br/>{c}% ({d}%)',
      backgroundColor: 'rgba(13, 23, 43, 0.9)',
      borderWidth: 0,
      textStyle: { color: '#E5EDFF' }
    },
    legend: {
      orient: 'vertical',
      right: 0,
      top: 'middle',
      textStyle: { color: '#cbd5f5', fontSize: 11 },
      itemWidth: 10,
      itemHeight: 10
    },
    series: [
      {
        type: 'pie',
        radius: ['52%', '72%'],
        center: ['35%', '50%'],
        avoidLabelOverlap: true,
        label: {
          show: true,
          color: '#dbeafe',
          formatter: '{d}%'
        },
        labelLine: {
          length: 10,
          length2: 8,
          lineStyle: { color: '#64748b' }
        },
        data: normalizedData.value
      }
    ]
  };
};

const renderChart = () => {
  if (!chartInstance.value) return;
  if (isEmpty.value) {
    chartInstance.value.clear();
    return;
  }
  chartInstance.value.setOption(buildOption(), true);
};

const initChart = () => {
  if (!chartEl.value) return;
  chartInstance.value = echarts.init(chartEl.value);
  renderChart();
};

const resizeChart = () => {
  chartInstance.value?.resize();
};

onMounted(() => {
  initChart();
  window.addEventListener('resize', resizeChart);
});

watch(
  () => props.data,
  () => {
    renderChart();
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
}

.industry-donut {
  width: 100%;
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
