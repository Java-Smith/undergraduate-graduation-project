<template>
  <el-container class="watchlist-page">
    <el-main class="watchlist-main">
      <!-- 顶部标题与说明 -->
      <div class="watchlist-header">
        <div class="watchlist-header-left">
          <h2 class="watchlist-title">我的自选</h2>
          <p class="watchlist-subtitle">
            该页面使用 `src/api/watchlist.ts` 通过 localStorage 模拟后端增删改查（500ms 网络延迟 Mock）。
          </p>
          <p class="watchlist-subtitle">
            当前用户：<span class="user-pill">{{ mockUser.userName }}</span>
          </p>
        </div>
      </div>

      <!-- 自选表格 -->
      <el-table
        :data="watchlistStore.items"
        v-loading="watchlistStore.loading"
        border
        stripe
        style="width: 100%"
        :empty-text="emptyText"
        @row-click="handleRowClick"
      >
        <el-table-column prop="fundCode" label="基金代码" width="130" />
        <el-table-column prop="fundName" label="基金名称" />
        <el-table-column label="添加时间" width="210">
          <template #default="{ row }">
            <span>{{ formatDateTime(row.addedAt) }}</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="190" align="center">
          <template #default="{ row }">
            <el-button
              type="danger"
              size="small"
              :loading="removingFundCode === row.fundCode"
              @click.stop="handleRemove(row.fundCode)"
            >
              删除/取消收藏
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-main>
  </el-container>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue';
import { useRouter } from 'vue-router';
import { ElMessage, ElMessageBox } from 'element-plus';
import type { WatchlistFund } from '../api/watchlist';
import { getMockUser } from '../api/mockUser';
import { useWatchlistStore } from '../stores/watchlistStore';

const router = useRouter();

const mockUser = getMockUser();

const watchlistStore = useWatchlistStore();

// 用于控制“删除按钮”loading 状态（避免表格全部按钮同时转圈）
const removingFundCode = ref<string | null>(null);

const emptyText = '暂无自选基金，请到「智能分析」里点击「⭐ 加入自选」';

const formatDateTime = (iso: string): string => {
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return '-';
  return d.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit'
  });
};

const loadWatchlist = async () => {
  try {
    await watchlistStore.refresh();
  } catch {
    ElMessage.error('获取自选失败，请稍后重试。');
  }
};

const handleRowClick = (row: WatchlistFund) => {
  // 交互闭环：从自选点击基金 -> 跳转到基金分析页，并携带 code 参数
  const code = row.fundCode.trim();
  if (!code) return;
  void router.push(`/analysis?code=${encodeURIComponent(code)}`);
};

const handleRemove = async (fundCode: string) => {
  if (!fundCode.trim()) return;

  try {
    await ElMessageBox.confirm(
      `确定要取消收藏 ${fundCode} 吗？`,
      '提示',
      {
        type: 'warning',
        confirmButtonText: '确认',
        cancelButtonText: '取消'
      }
    );
  } catch {
    // 用户在弹窗中点击“取消”属于正常交互，不需要额外报错提示
    return;
  }

  removingFundCode.value = fundCode;
  try {
    await watchlistStore.removeFromWatchlistByCode(fundCode);
    ElMessage.success('已取消收藏');
  } catch {
    ElMessage.error('取消收藏失败，请稍后重试。');
  } finally {
    removingFundCode.value = null;
  }
};

onMounted(() => {
  void loadWatchlist();
});
</script>

<style scoped>
.watchlist-page {
  min-height: 100vh;
  background: radial-gradient(circle at top left, #0b1635 0, #050816 45%, #020617 100%);
  color: #e5edff;
}

.watchlist-main {
  padding: 16px 32px 24px;
  display: flex;
  flex-direction: column;
  gap: 12px;
  box-sizing: border-box;
}

.watchlist-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 6px;
}

.watchlist-title {
  margin: 0;
  font-size: 20px;
  font-weight: 700;
  letter-spacing: 0.04em;
}

.watchlist-subtitle {
  margin: 6px 0 0;
  font-size: 12px;
  color: #9ca3af;
  line-height: 1.7;
  max-width: 820px;
}

.user-pill {
  display: inline-flex;
  align-items: center;
  padding: 2px 10px;
  border-radius: 999px;
  border: 1px solid rgba(34, 197, 94, 0.45);
  background: rgba(34, 197, 94, 0.12);
  color: #bbf7d0;
  font-weight: 600;
}

/* Element Plus 表格的暗色主题适配（尽量使用变量而不是强行覆盖全部默认样式） */
:deep(.el-table) {
  background: rgba(15, 23, 42, 0.7);
}

:deep(.el-table__header th) {
  background: rgba(15, 23, 42, 0.9);
  color: #e5edff;
}

:deep(.el-table__cell) {
  color: #e5edff;
}
/* 修复暗色背景下表格单元格默认白底 */
::deep(.el-table__body),
::deep(.el-table__body-wrapper) {
  background-color: rgba(15, 23, 42, 0.7) !important;
}

::deep(.el-table__cell) {
  background-color: rgba(15, 23, 42, 0.7) !important;
}

::deep(.el-table__row--striped .el-table__cell) {
  background-color: rgba(15, 23, 42, 0.55) !important;
}

/* 修复 v-loading 遮罩在暗色背景下过亮 */
::deep(.el-loading-mask) {
  background-color: rgba(2, 6, 23, 0.65) !important;
}
/* 修复暗色背景下表格加载“白条/白底”问题（兜底规则，避免 :::deep 拼写影响） */
:deep(.el-table__body),
:deep(.el-table__body-wrapper) {
  background-color: rgba(15, 23, 42, 0.7) !important;
}

:deep(.el-table__cell) {
  background-color: rgba(15, 23, 42, 0.7) !important;
}

:deep(.el-table__row--striped .el-table__cell) {
  background-color: rgba(15, 23, 42, 0.55) !important;
}

:deep(.el-loading-mask) {
  background-color: rgba(2, 6, 23, 0.65) !important;
}
</style>

