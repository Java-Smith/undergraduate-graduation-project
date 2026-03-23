/**
 * Vue Router 路由配置
 *
 * 本项目原先使用 App.vue 内部“多组件切换”来实现页面导航。
 * 现在为了支持 URL 级导航与未来 Flask 后端对接，迁移到 vue-router。
 */

import { createRouter, createWebHistory, type RouteRecordRaw } from 'vue-router';

import HomeLandingPage from '../views/HomeLandingPage.vue';
import MarketOverviewPage from '../views/MarketOverviewPage.vue';
import FundAnalysisPage from '../views/FundAnalysisPage.vue';
import FundPkRoomPage from '../views/FundPkRoomPage.vue';
import Watchlist from '../views/Watchlist.vue';

const routes: RouteRecordRaw[] = [
  // 默认进入首页（与之前 activeView = 'home' 行为保持一致）
  { path: '/', redirect: '/home' },
  { path: '/home', component: HomeLandingPage },
  { path: '/market', component: MarketOverviewPage },
  // 你的需求：顶栏“智能分析”路由
  { path: '/fund', component: FundAnalysisPage },
  // 交互闭环：从自选点击后跳转到带参分析页
  { path: '/analysis', component: FundAnalysisPage },
  { path: '/fundPk', component: FundPkRoomPage },
  // 你的需求：顶栏“我的自选”路由
  { path: '/watchlist', component: Watchlist },

  // 兜底：未知路由回到首页
  { path: '/:pathMatch(.*)*', redirect: '/home' }
];

const router = createRouter({
  history: createWebHistory(),
  routes
});

export default router;

