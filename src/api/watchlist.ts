/**
 * 自选基金（Watchlist）API 模拟层
 *
 * 设计目标：
 * 1) UI 层永远只依赖这里的三个异步函数（未来可无缝替换为 Flask + axios 请求）
 * 2) 采用 localStorage 模拟“后端增删改查”
 * 3) 通过 setTimeout 人为制造 500ms 网络延迟，模拟真实接口体验
 *
 * 注意：
 * - 该文件只负责“数据与网络形态”，不包含任何 UI 逻辑
 * - 所有异常必须显式抛出，禁止静默失败
 */

import { CURRENT_USER_ID } from './mockUser';

export interface WatchlistFund {
  fundCode: string;
  fundName: string;
  /**
   * ISO 8601 时间字符串
   * - 例如：2026-03-23T12:34:56.789Z
   */
  addedAt: string;
}

export interface WatchlistFundInput {
  fundCode: string;
  fundName: string;
}

// localStorage key 必须带上用户 ID，确保“多用户自选”互不串数据
const WATCHLIST_STORAGE_KEY = `watchlist_${CURRENT_USER_ID}`;

const delay = (ms: number) =>
  new Promise<void>((resolve) => {
    setTimeout(resolve, ms);
  });

/**
 * 封装“500ms 网络延迟 + 显式错误处理”的通用器
 */
const simulateNetwork = async <T>(fn: () => T): Promise<T> => {
  await delay(500);
  // 这里不吞异常：让 UI 能捕获并给出反馈
  return fn();
};

const safeParseJsonArray = (raw: string): unknown => {
  try {
    return JSON.parse(raw);
  } catch {
    // parse 失败视为数据损坏，由上层决定如何恢复
    return null;
  }
};

const normalizeFundCode = (value: string): string => {
  const trimmed = value.trim();
  if (!trimmed) {
    throw new Error('基金代码不能为空');
  }
  // 基金代码通常为数字，但这里不强制格式，只做基本长度与可读性校验
  if (trimmed.length < 4 || trimmed.length > 20) {
    throw new Error('基金代码长度不合法');
  }
  return trimmed;
};

const normalizeFundName = (value: string): string => {
  const trimmed = value.trim();
  if (!trimmed) {
    throw new Error('基金名称不能为空');
  }
  if (trimmed.length > 80) {
    // 约束展示长度，避免异常超长字符串挤压 UI
    throw new Error('基金名称过长');
  }
  return trimmed;
};

const readWatchlistFromStorage = (): WatchlistFund[] => {
  try {
    const raw = localStorage.getItem(WATCHLIST_STORAGE_KEY);
    if (!raw) return [];

    const parsed = safeParseJsonArray(raw);
    if (!Array.isArray(parsed)) return [];

    const normalized: WatchlistFund[] = [];
    for (const item of parsed) {
      if (
        !item ||
        typeof item !== 'object' ||
        !('fundCode' in item) ||
        !('fundName' in item) ||
        !('addedAt' in item)
      ) {
        continue;
      }

      const fundCode = (item as any).fundCode;
      const fundName = (item as any).fundName;
      const addedAt = (item as any).addedAt;

      if (typeof fundCode !== 'string' || typeof fundName !== 'string') continue;
      if (typeof addedAt !== 'string') continue;

      // 基础兜底：如果 addedAt 非法，则用当前时间修复
      const addedAtDate = new Date(addedAt);
      const safeAddedAt = Number.isNaN(addedAtDate.getTime())
        ? new Date().toISOString()
        : addedAt;

      normalized.push({ fundCode, fundName, addedAt: safeAddedAt });
    }

    return normalized;
  } catch (error) {
    // localStorage 可能被浏览器策略禁用（隐私模式/权限等）
    throw new Error('读取自选数据失败：localStorage 不可用');
  }
};

const writeWatchlistToStorage = (list: WatchlistFund[]): void => {
  try {
    localStorage.setItem(WATCHLIST_STORAGE_KEY, JSON.stringify(list));
  } catch {
    throw new Error('写入自选数据失败：localStorage 不可用');
  }
};

const buildWatchlistFund = (input: WatchlistFundInput): WatchlistFund => {
  const fundCode = normalizeFundCode(input.fundCode);
  const fundName = normalizeFundName(input.fundName);
  return {
    fundCode,
    fundName,
    addedAt: new Date().toISOString()
  };
};

/**
 * 获取收藏列表
 */
export const getWatchlist = async (): Promise<WatchlistFund[]> => {
  return simulateNetwork(() => {
    const list = readWatchlistFromStorage();
    // 为了展示一致性：按添加时间倒序
    return [...list].sort(
      (a, b) => new Date(b.addedAt).getTime() - new Date(a.addedAt).getTime()
    );
  });
};

/**
 * 添加基金到收藏
 * @returns 更新后的收藏列表
 */
export const addTOWatchlist = async (
  fund: WatchlistFundInput
): Promise<WatchlistFund[]> => {
  return simulateNetwork(() => {
    const newFund = buildWatchlistFund(fund);
    const list = readWatchlistFromStorage();

    // 已存在则不新增（也不更新 addedAt，避免“重复点击导致时间跳变”）
    const exists = list.some((item) => item.fundCode === newFund.fundCode);
    if (exists) {
      return [...list].sort(
        (a, b) => new Date(b.addedAt).getTime() - new Date(a.addedAt).getTime()
      );
    }

    const next = [newFund, ...list];
    writeWatchlistToStorage(next);
    return next.sort(
      (a, b) => new Date(b.addedAt).getTime() - new Date(a.addedAt).getTime()
    );
  });
};

/**
 * 从收藏中移除
 * @returns 更新后的收藏列表
 */
export const removeFromWatchlist = async (
  fundCode: string
): Promise<WatchlistFund[]> => {
  return simulateNetwork(() => {
    const normalizedCode = normalizeFundCode(fundCode);
    const list = readWatchlistFromStorage();

    const next = list.filter((item) => item.fundCode !== normalizedCode);
    writeWatchlistToStorage(next);

    return [...next].sort(
      (a, b) => new Date(b.addedAt).getTime() - new Date(a.addedAt).getTime()
    );
  });
};

