<template>
  <el-container class="app-shell">
    <!-- 顶部全局导航 -->
    <el-header class="app-shell-header">
      <div class="app-shell-header-left">
        <span class="app-shell-logo">AI</span>
        <div class="app-shell-title-block">
          <span class="app-shell-title">智能基金分析辅助系统</span>
          <span class="app-shell-subtitle">市场大盘 + 基金诊断的一体化投研面板 · Demo</span>
        </div>
      </div>
      <div class="app-shell-header-right">
        <el-menu
          mode="horizontal"
          :default-active="activeView"
          class="app-shell-menu"
          @select="handleMenuSelect"
        >
          <el-menu-item index="home">
            首页概览
          </el-menu-item>
          <el-menu-item index="market">
            市场大盘看板
          </el-menu-item>
          <el-menu-item index="fund">
            基金分析助手
          </el-menu-item>
          <el-menu-item index="fundPk">
            基金 PK 室
          </el-menu-item>
        </el-menu>
      </div>
    </el-header>

    <!-- 主体区域：按视图切换页面 -->
    <el-main class="app-shell-main">
      <component :is="currentViewComponent" @navigate="handleNavigate" />
    </el-main>
  </el-container>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue';
import HomeLandingPage from './views/HomeLandingPage.vue';
import MarketOverviewPage from './views/MarketOverviewPage.vue';
import FundAnalysisPage from './views/FundAnalysisPage.vue';
import FundPkRoomPage from './views/FundPkRoomPage.vue';

type AppView = 'home' | 'market' | 'fund' | 'fundPk';

const activeView = ref<AppView>('home');

const currentViewComponent = computed(() => {
  if (activeView.value === 'market') return MarketOverviewPage;
  if (activeView.value === 'fund') return FundAnalysisPage;
  if (activeView.value === 'fundPk') return FundPkRoomPage;
  return HomeLandingPage;
});

const handleMenuSelect = (index: string) => {
  if (index === 'market' || index === 'fund' || index === 'home' || index === 'fundPk') {
    activeView.value = index as AppView;
  }
};

const handleNavigate = (target: AppView) => {
  activeView.value = target;
};
</script>

<style scoped>
.app-shell {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  background-color: #020617;
}

.app-shell-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 60px;
  padding: 0 28px;
  box-sizing: border-box;
  backdrop-filter: blur(14px);
  background: linear-gradient(
    90deg,
    rgba(15, 23, 42, 0.98),
    rgba(15, 23, 42, 0.9)
  );
  border-bottom: 1px solid rgba(148, 163, 184, 0.5);
}

.app-shell-header-left {
  display: flex;
  align-items: center;
  gap: 10px;
}

.app-shell-logo {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 28px;
  height: 28px;
  border-radius: 999px;
  background: linear-gradient(135deg, #2563eb, #22c55e);
  color: #f9fafb;
  font-size: 13px;
  font-weight: 700;
}

.app-shell-title-block {
  display: flex;
  flex-direction: column;
}

.app-shell-title {
  font-size: 18px;
  font-weight: 600;
  letter-spacing: 0.04em;
  color: #e5edff;
}

.app-shell-subtitle {
  font-size: 11px;
  color: #9ca3af;
}

.app-shell-header-right {
  display: flex;
  align-items: center;
}

.app-shell-menu {
  background-color: transparent;
  border-bottom: none;
}

.app-shell-menu :deep(.el-menu-item) {
  color: #cbd5f5;
  font-size: 13px;
}

.app-shell-menu :deep(.el-menu-item.is-active) {
  color: #f9fafb;
  border-bottom: 2px solid #3b82f6;
}

.app-shell-main {
  padding: 0;
}
</style>

