<template>
  <el-button
    class="watchlist-star"
    :class="{ 'is-collected': isCollected }"
    plain
    :loading="isSubmitting"
    :disabled="isSubmitting || !normalizedFundCode || !normalizedFundName"
    @click="handleToggleWatchlist"
  >
    <el-icon class="watchlist-star__icon">
      <StarFilled v-if="isCollected" />
      <Star v-else />
    </el-icon>
    <span class="watchlist-star__text">{{ isCollected ? '已自选' : '加入自选' }}</span>
  </el-button>
</template>

<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue';
import { ElMessage } from 'element-plus';
import { Star, StarFilled } from '@element-plus/icons-vue';
import { useWatchlistStore } from '../stores/watchlistStore';

const props = defineProps<{
  fundCode: string;
  fundName: string;
}>();

const watchlistStore = useWatchlistStore();
const isSubmitting = ref(false);
const isCollected = ref(false);

const normalizedFundCode = computed(() => String(props.fundCode || '').trim());
const normalizedFundName = computed(() => String(props.fundName || '').trim());

const syncCollectedState = async () => {
  const fundCode = normalizedFundCode.value;
  if (!fundCode) {
    isCollected.value = false;
    return;
  }

  await watchlistStore.refresh();
  isCollected.value = watchlistStore.isFundWatchlisted(fundCode);
};

const handleToggleWatchlist = async () => {
  const fundCode = normalizedFundCode.value;
  const fundName = normalizedFundName.value;

  if (!fundCode || !fundName || isSubmitting.value) {
    return;
  }

  isSubmitting.value = true;
  try {
    if (isCollected.value) {
      await watchlistStore.removeFromWatchlistByCode(fundCode);
      isCollected.value = false;
      ElMessage.success('已取消自选');
      return;
    }

    await watchlistStore.addToWatchlist({
      fundCode,
      fundName
    });
    isCollected.value = true;
    ElMessage.success('已加入自选');
  } catch (error) {
    const message = error instanceof Error ? error.message : '自选操作失败，请稍后重试';
    ElMessage.error(message);
  } finally {
    isSubmitting.value = false;
  }
};

watch(
  () => normalizedFundCode.value,
  () => {
    void syncCollectedState();
  },
  { immediate: true }
);

onMounted(() => {
  void syncCollectedState();
});
</script>

<style scoped>
.watchlist-star {
  --star-border-color: rgba(255, 255, 255, 0.1);
  --star-text-color: #cbd5e1;
  --star-bg-color: transparent;
  --star-hover-bg-color: rgba(255, 255, 255, 0.05);
  --star-icon-color: #94a3b8;
  --star-shadow-color: transparent;
  min-width: auto;
  height: 32px;
  padding: 0 12px;
  border-radius: 999px;
  border-color: var(--star-border-color) !important;
  background: var(--star-bg-color) !important;
  color: var(--star-text-color) !important;
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.03), 0 0 0 1px var(--star-shadow-color);
  transition: background 0.2s ease, border-color 0.2s ease, color 0.2s ease, box-shadow 0.2s ease, transform 0.2s ease;
  backdrop-filter: blur(12px);
}

.watchlist-star:hover,
.watchlist-star:focus-visible {
  background: var(--star-hover-bg-color) !important;
  border-color: rgba(255, 255, 255, 0.14) !important;
  color: #f8fafc !important;
  transform: translateY(-1px);
}

.watchlist-star.is-collected {
  --star-border-color: rgba(251, 191, 36, 0.28);
  --star-text-color: #f8fafc;
  --star-icon-color: #fbbf24;
  --star-shadow-color: rgba(251, 191, 36, 0.08);
}

.watchlist-star :deep(.el-icon) {
  color: var(--star-icon-color);
}

.watchlist-star :deep(.el-button__loader) {
  margin-right: 6px;
}

.watchlist-star__icon {
  margin-right: 6px;
  font-size: 14px;
}

.watchlist-star__text {
  font-size: 12px;
  font-weight: 600;
  letter-spacing: 0.02em;
  white-space: nowrap;
}
</style>
