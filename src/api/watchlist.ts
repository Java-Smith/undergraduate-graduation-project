/**
 * 自选基金（Watchlist）API 实现（真实后端版）
 *
 * 后端契约：
 * - GET /api/watchlist
 * - POST /api/watchlist
 * - DELETE /api/watchlist/<code>
 *
 * 成功响应：
 * {"code": 200, "msg": "...", "data": {"userId": "...", "items": [...]}}
 */

import axios, { type AxiosError } from 'axios';

export interface WatchlistFund {
  fundCode: string;
  fundName: string;
  addedAt: string;
}

export interface WatchlistFundInput {
  fundCode: string;
  fundName: string;
}

interface ApiResponse<T> {
  code: number;
  msg: string;
  data: T;
}

interface WatchlistResponseData {
  userId: string;
  items: WatchlistFund[];
}

const watchlistRequest = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:5000',
  timeout: 8000
});

const normalizeFundCode = (value: string): string => {
  const trimmed = value.trim();
  if (!trimmed) {
    throw new Error('基金代码不能为空');
  }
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
    throw new Error('基金名称过长');
  }
  return trimmed;
};

const buildRequestError = (error: unknown): Error => {
  if (axios.isAxiosError(error)) {
    const axiosError = error as AxiosError<ApiResponse<unknown>>;
    const message = axiosError.response?.data?.msg?.trim();
    if (message) {
      return new Error(message);
    }
    return new Error('自选接口请求失败，请稍后重试');
  }

  if (error instanceof Error) {
    return error;
  }

  return new Error('自选接口请求异常');
};

const extractWatchlistItems = (response: ApiResponse<WatchlistResponseData>): WatchlistFund[] => {
  if (response.code !== 200) {
    throw new Error(response.msg || '自选接口返回失败');
  }

  const items = response.data?.items;
  if (!Array.isArray(items)) {
    throw new Error('自选数据格式异常：items 不是数组');
  }

  return items;
};

export const getWatchlist = async (): Promise<WatchlistFund[]> => {
  try {
    const response = await watchlistRequest.get<ApiResponse<WatchlistResponseData>>('/api/watchlist');
    return extractWatchlistItems(response.data);
  } catch (error) {
    throw buildRequestError(error);
  }
};

export const addTOWatchlist = async (fund: WatchlistFundInput): Promise<WatchlistFund[]> => {
  const fundCode = normalizeFundCode(fund.fundCode);
  const fundName = normalizeFundName(fund.fundName);

  try {
    const response = await watchlistRequest.post<ApiResponse<WatchlistResponseData>>('/api/watchlist', {
      fundCode,
      fundName
    });
    return extractWatchlistItems(response.data);
  } catch (error) {
    throw buildRequestError(error);
  }
};

export const removeFromWatchlist = async (fundCode: string): Promise<WatchlistFund[]> => {
  const normalizedCode = normalizeFundCode(fundCode);

  try {
    const response = await watchlistRequest.delete<ApiResponse<WatchlistResponseData>>(
      `/api/watchlist/${encodeURIComponent(normalizedCode)}`
    );
    return extractWatchlistItems(response.data);
  } catch (error) {
    throw buildRequestError(error);
  }
};
