/**
 * 自选基金（Watchlist）全局状态缓存
 *
 * 目标：
 * - 避免各页面反复调用 getWatchlist
 * - 在“加入/取消收藏”后，能自动让各页面同步响应
 * - 后续把 api/watchlist.ts 中的 localStorage Mock 替换成真实 Flask + axios 时，
 *   UI 与状态联动逻辑无需大改
 */

import { defineStore } from 'pinia';
import {
  addTOWatchlist,
  getWatchlist,
  removeFromWatchlist,
  type WatchlistFund,
  type WatchlistFundInput
} from '../api/watchlist';

export const useWatchlistStore = defineStore('watchlist', {
  state: () => ({
    items: [] as WatchlistFund[],
    isLoaded: false,
    loading: false
  }),

  getters: {
    /**
     * 判断某只基金是否在自选中
     */
    isFundWatchlisted:
      (state) =>
      (fundCode: string): boolean => {
        const code = fundCode.trim();
        if (!code) return false;
        return state.items.some((item) => item.fundCode === code);
      }
  },

  actions: {
    /**
     * 拉取自选列表
     * @param force 是否强制刷新（即便已经 loaded 过）
     */
    async refresh(force = false): Promise<WatchlistFund[]> {
      if (this.loading) return this.items;
      if (this.isLoaded && !force) return this.items;

      this.loading = true;
      try {
        const next = await getWatchlist();
        this.items = next;
        this.isLoaded = true;
        return next;
      } finally {
        this.loading = false;
      }
    },

    /**
     * 加入自选
     */
    async addToWatchlist(fund: WatchlistFundInput): Promise<WatchlistFund[]> {
      this.loading = true;
      try {
        const next = await addTOWatchlist(fund);
        this.items = next;
        this.isLoaded = true;
        return next;
      } finally {
        this.loading = false;
      }
    },

    /**
     * 取消收藏
     */
    async removeFromWatchlistByCode(
      fundCode: string
    ): Promise<WatchlistFund[]> {
      this.loading = true;
      try {
        const next = await removeFromWatchlist(fundCode);
        this.items = next;
        this.isLoaded = true;
        return next;
      } finally {
        this.loading = false;
      }
    }
  }
});

