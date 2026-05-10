import axios, { type AxiosError } from 'axios';

interface ApiResponse<T> {
  code: number;
  msg: string;
  data: T;
}

export interface MarketAnalysisSentiment {
  level: string;
  score: number;
  advanceDeclineRatio: number;
  comment: string;
}

export interface MarketAnalysis {
  dominantIndex: string;
  sentiment: MarketAnalysisSentiment;
  styleBias: string;
  riskHint: string;
  generatedAt: string;
}

export interface MarketOverviewApiItem {
  name: string;
  latest: number;
  change: number;
  changeRate: number;
  amount?: number;
  open?: number;
  prevClose?: number;
  high?: number;
  low?: number;
}

export interface IndexTrendApiItem {
  date: string;
  shClose: number;
  hs300Close: number;
}

export interface MarketTemperatureApiData {
  advanceCount: number;
  declineCount: number;
  flatCount: number;
  advanceDeclineRatio: number;
  summary?: string;
  summaryGeneratedAt?: string;
}

export type IntensityLevel = 'strong' | 'medium' | 'weak';

export interface SectorFlow {
  name: string;
  netInflow: number;
  direction: 'in' | 'out';
  intensity: IntensityLevel;
}

export interface HotConcept {
  name: string;
  changeRate: number;
}

const marketRequest = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:5000',
  timeout: 15000
});

const marketAIRequest = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:5000',
  timeout: 35000
});

const buildMarketRequestError = (error: unknown, fallbackMessage: string): Error => {
  if (axios.isAxiosError(error)) {
    const axiosError = error as AxiosError<ApiResponse<unknown>>;
    const message = axiosError.response?.data?.msg?.trim();
    if (message) {
      return new Error(message);
    }
    return new Error(fallbackMessage);
  }

  if (error instanceof Error) {
    return error;
  }

  return new Error(fallbackMessage);
};

const getApiData = async <T>(url: string, fallbackMessage: string): Promise<T> => {
  try {
    const response = await marketRequest.get<ApiResponse<T>>(url);
    const payload = response.data;

    if (payload.code !== 200) {
      throw new Error(payload.msg || fallbackMessage);
    }

    return payload.data;
  } catch (error) {
    throw buildMarketRequestError(error, fallbackMessage);
  }
};

const getAIApiData = async <T>(url: string, fallbackMessage: string): Promise<T> => {
  try {
    const response = await marketAIRequest.get<ApiResponse<T>>(url);
    const payload = response.data;

    if (payload.code !== 200) {
      throw new Error(payload.msg || fallbackMessage);
    }

    return payload.data;
  } catch (error) {
    throw buildMarketRequestError(error, fallbackMessage);
  }
};

const normalizeSentiment = (payload: unknown): MarketAnalysisSentiment => {
  const safePayload = payload && typeof payload === 'object'
    ? (payload as Partial<MarketAnalysisSentiment>)
    : {};

  return {
    level: typeof safePayload.level === 'string' && safePayload.level.trim()
      ? safePayload.level.trim()
      : '未知',
    score: Number.isFinite(Number(safePayload.score)) ? Number(safePayload.score) : 0,
    advanceDeclineRatio: Number.isFinite(Number(safePayload.advanceDeclineRatio))
      ? Number(safePayload.advanceDeclineRatio)
      : 0,
    comment: typeof safePayload.comment === 'string' && safePayload.comment.trim()
      ? safePayload.comment.trim()
      : '暂无情绪解读'
  };
};

const normalizeMarketAnalysis = (payload: unknown): MarketAnalysis => {
  const safePayload = payload && typeof payload === 'object'
    ? (payload as Partial<MarketAnalysis>)
    : {};

  return {
    dominantIndex: typeof safePayload.dominantIndex === 'string' && safePayload.dominantIndex.trim()
      ? safePayload.dominantIndex.trim()
      : '暂无主导指数洞察',
    sentiment: normalizeSentiment(safePayload.sentiment),
    styleBias: typeof safePayload.styleBias === 'string' && safePayload.styleBias.trim()
      ? safePayload.styleBias.trim()
      : '暂无风格偏好洞察',
    riskHint: typeof safePayload.riskHint === 'string' && safePayload.riskHint.trim()
      ? safePayload.riskHint.trim()
      : '暂无风险提示',
    generatedAt: typeof safePayload.generatedAt === 'string' && safePayload.generatedAt.trim()
      ? safePayload.generatedAt.trim()
      : '-'
  };
};

export const fetchMarketOverview = async (): Promise<MarketOverviewApiItem[]> => {
  const data = await getApiData<unknown[]>('/api/market/overview', '市场概览接口请求失败，请稍后重试');

  if (!Array.isArray(data)) {
    throw new Error('市场概览数据格式异常');
  }

  return data.map((item) => {
    const safeItem = item && typeof item === 'object'
      ? (item as Partial<MarketOverviewApiItem>)
      : {};

    return {
      name: typeof safeItem.name === 'string' ? safeItem.name : '未知指数',
      latest: Number.isFinite(Number(safeItem.latest)) ? Number(safeItem.latest) : 0,
      change: Number.isFinite(Number(safeItem.change)) ? Number(safeItem.change) : 0,
      changeRate: Number.isFinite(Number(safeItem.changeRate)) ? Number(safeItem.changeRate) : 0,
      amount: Number.isFinite(Number(safeItem.amount)) ? Number(safeItem.amount) : 0,
      open: Number.isFinite(Number(safeItem.open)) ? Number(safeItem.open) : 0,
      prevClose: Number.isFinite(Number(safeItem.prevClose)) ? Number(safeItem.prevClose) : 0,
      high: Number.isFinite(Number(safeItem.high)) ? Number(safeItem.high) : 0,
      low: Number.isFinite(Number(safeItem.low)) ? Number(safeItem.low) : 0
    };
  });
};

export const fetchMarketTrend = async (): Promise<IndexTrendApiItem[]> => {
  const data = await getApiData<unknown[]>('/api/market/trend', '市场走势接口请求失败，请稍后重试');

  if (!Array.isArray(data)) {
    throw new Error('市场走势数据格式异常');
  }

  return data.map((item) => {
    const safeItem = item && typeof item === 'object'
      ? (item as Partial<IndexTrendApiItem>)
      : {};

    return {
      date: typeof safeItem.date === 'string' ? safeItem.date : '-',
      shClose: Number.isFinite(Number(safeItem.shClose)) ? Number(safeItem.shClose) : 0,
      hs300Close: Number.isFinite(Number(safeItem.hs300Close)) ? Number(safeItem.hs300Close) : 0
    };
  });
};

export const fetchMarketTemperature = async (): Promise<MarketTemperatureApiData> => {
  const data = await getAIApiData<unknown>('/api/market/temperature', '市场温度计接口请求失败，请稍后重试');
  const safeData = data && typeof data === 'object'
    ? (data as Partial<MarketTemperatureApiData>)
    : {};

  return {
    advanceCount: Number.isFinite(Number(safeData.advanceCount)) ? Number(safeData.advanceCount) : 0,
    declineCount: Number.isFinite(Number(safeData.declineCount)) ? Number(safeData.declineCount) : 0,
    flatCount: Number.isFinite(Number(safeData.flatCount)) ? Number(safeData.flatCount) : 0,
    advanceDeclineRatio: Number.isFinite(Number(safeData.advanceDeclineRatio))
      ? Number(safeData.advanceDeclineRatio)
      : 0,
    summary: typeof safeData.summary === 'string' && safeData.summary.trim()
      ? safeData.summary.trim()
      : '',
    summaryGeneratedAt: typeof safeData.summaryGeneratedAt === 'string' && safeData.summaryGeneratedAt.trim()
      ? safeData.summaryGeneratedAt.trim()
      : ''
  };
};

export const fetchSectorFlows = async (): Promise<SectorFlow[]> => {
  const data = await getApiData<unknown[]>('/api/market/sector-flows', '行业资金流接口请求失败，请稍后重试');

  if (!Array.isArray(data)) {
    throw new Error('行业资金流数据格式异常');
  }

  return data.map((item) => {
    const safeItem = item && typeof item === 'object'
      ? (item as Partial<SectorFlow>)
      : {};

    return {
      name: typeof safeItem.name === 'string' ? safeItem.name : '未知板块',
      netInflow: Number.isFinite(Number(safeItem.netInflow)) ? Number(safeItem.netInflow) : 0,
      direction: safeItem.direction === 'out' ? 'out' : 'in',
      intensity: safeItem.intensity === 'strong' || safeItem.intensity === 'medium' || safeItem.intensity === 'weak'
        ? safeItem.intensity
        : 'weak'
    };
  });
};


export const fetchHotConcepts = async (): Promise<HotConcept[]> => {
  const data = await getApiData<unknown[]>('/api/market/hot-concepts', '热门题材接口请求失败，请稍后重试');

  if (!Array.isArray(data)) {
    throw new Error('热门题材数据格式异常');
  }

  return data.map((item) => {
    const safeItem = item && typeof item === 'object'
      ? (item as Partial<HotConcept>)
      : {};

    return {
      name: typeof safeItem.name === 'string' ? safeItem.name : '未知题材',
      changeRate: Number.isFinite(Number(safeItem.changeRate)) ? Number(safeItem.changeRate) : 0
    };
  });
};

export const fetchMarketAnalysis = async (): Promise<MarketAnalysis> => {
  const data = await getAIApiData<unknown>('/api/market/analysis', '市场分析接口请求失败，请稍后重试');
  return normalizeMarketAnalysis(data);
};
