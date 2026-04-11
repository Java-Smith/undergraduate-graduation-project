"""基金数据服务：对接 AKShare 获取基金基础信息与历史净值序列。"""

from __future__ import annotations

import time
from datetime import datetime
from typing import Any, Dict

import akshare as ak
import numpy as np
import pandas as pd

from services.llm_service import generate_fund_diagnosis
from utils.exceptions import BusinessError, ExternalAPIError

_FUND_NAME_CACHE_TTL_SECONDS = 60 * 30
_FUND_HISTORY_POINT_LIMIT = 60
_FUND_HOLDING_TOP_LIMIT = 10
_NO_HOLDING_PUBLIC_DATA_MESSAGE = "暂无持仓公开数据"
_FUND_NAME_CACHE: Dict[str, Any] = {
    "mapping": {},
    "loaded_at": 0.0,
}


def _pick_first_existing_column(dataframe: pd.DataFrame, candidates: list[str]) -> str | None:
    """从候选列中挑选第一个存在的列名。"""
    for column_name in candidates:
        if column_name in dataframe.columns:
            return column_name
    return None


def _load_fund_nav_dataframe(fund_code: str) -> pd.DataFrame:
    """拉取并标准化基金净值数据。"""
    try:
        raw_dataframe = ak.fund_open_fund_info_em(symbol=fund_code, indicator="单位净值走势")
    except Exception as exc:
        raise ExternalAPIError("AKShare 服务调用失败，请稍后重试") from exc

    if raw_dataframe is None or raw_dataframe.empty:
        raise BusinessError("未查询到该基金数据，请检查基金代码")

    date_column = _pick_first_existing_column(raw_dataframe, ["净值日期", "日期", "date"])
    nav_column = _pick_first_existing_column(raw_dataframe, ["单位净值", "净值", "nav"])
    daily_growth_column = _pick_first_existing_column(
        raw_dataframe, ["日增长率", "日增长率(%)", "dailyGrowthRate"]
    )

    if date_column is None or nav_column is None:
        raise ExternalAPIError("基金数据字段异常，请稍后重试")

    dataframe = raw_dataframe.copy()
    dataframe["date"] = pd.to_datetime(dataframe[date_column], errors="coerce")
    dataframe["nav"] = pd.to_numeric(dataframe[nav_column], errors="coerce")

    if daily_growth_column is not None:
        dataframe["daily_growth_rate"] = pd.to_numeric(
            dataframe[daily_growth_column], errors="coerce"
        )
    else:
        dataframe["daily_growth_rate"] = np.nan

    dataframe = dataframe[["date", "nav", "daily_growth_rate"]].dropna(subset=["date", "nav"])
    dataframe = dataframe.sort_values(by="date").reset_index(drop=True)

    if dataframe.empty:
        raise BusinessError("基金净值数据为空，请稍后重试")

    return dataframe


def _load_fund_name_mapping_from_ak() -> Dict[str, str]:
    """从 AKShare 拉取基金名称映射。"""
    try:
        name_dataframe = ak.fund_name_em()
    except Exception as exc:
        raise ExternalAPIError("AKShare 基金名称服务调用失败") from exc

    if name_dataframe is None or name_dataframe.empty:
        raise ExternalAPIError("基金名称数据为空")

    code_column = _pick_first_existing_column(name_dataframe, ["基金代码", "代码", "fund_code"])
    name_column = _pick_first_existing_column(name_dataframe, ["基金简称", "基金名称", "名称", "name"])

    if code_column is None or name_column is None:
        raise ExternalAPIError("基金名称字段异常")

    mapped_dataframe = name_dataframe[[code_column, name_column]].copy()
    mapped_dataframe[code_column] = mapped_dataframe[code_column].astype(str).str.strip()
    mapped_dataframe[name_column] = mapped_dataframe[name_column].astype(str).str.strip()
    mapped_dataframe = mapped_dataframe[
        (mapped_dataframe[code_column] != "") & (mapped_dataframe[name_column] != "")
    ]

    if mapped_dataframe.empty:
        raise ExternalAPIError("基金名称映射为空")

    return dict(zip(mapped_dataframe[code_column], mapped_dataframe[name_column]))


def _get_fund_name(fund_code: str) -> str | None:
    """通过缓存 + AKShare 查询基金中文简称。"""
    now = time.time()
    mapping = _FUND_NAME_CACHE.get("mapping", {})
    loaded_at = float(_FUND_NAME_CACHE.get("loaded_at", 0.0))

    should_refresh = (not mapping) or ((now - loaded_at) > _FUND_NAME_CACHE_TTL_SECONDS)

    if should_refresh:
        try:
            mapping = _load_fund_name_mapping_from_ak()
            _FUND_NAME_CACHE["mapping"] = mapping
            _FUND_NAME_CACHE["loaded_at"] = now
        except Exception:
            mapping = _FUND_NAME_CACHE.get("mapping", {})

    if not isinstance(mapping, dict):
        return None

    matched_name = mapping.get(fund_code)
    if matched_name is None:
        return None

    normalized_name = str(matched_name).strip()
    return normalized_name or None


def _build_history_payload(nav_dataframe: pd.DataFrame) -> Dict[str, list[Any]] | None:
    """将净值数据标准化为前端折线图可直接消费的历史序列。"""
    if nav_dataframe.empty:
        return None

    trimmed_dataframe = nav_dataframe.tail(_FUND_HISTORY_POINT_LIMIT).copy()
    if trimmed_dataframe.empty:
        return None

    trimmed_dataframe["date"] = pd.to_datetime(trimmed_dataframe["date"], errors="coerce")
    trimmed_dataframe["nav"] = pd.to_numeric(trimmed_dataframe["nav"], errors="coerce")
    trimmed_dataframe = trimmed_dataframe.dropna(subset=["date", "nav"])

    if trimmed_dataframe.empty:
        return None

    dates = trimmed_dataframe["date"].dt.strftime("%Y-%m-%d").tolist()
    values = [round(float(value), 4) for value in trimmed_dataframe["nav"].tolist()]

    if not dates or not values or len(dates) != len(values):
        return None

    return {
        "dates": dates,
        "values": values,
    }


def _calc_one_year_return(nav_dataframe: pd.DataFrame) -> float:
    """计算近一年收益率（小数形式）。"""
    latest_row = nav_dataframe.iloc[-1]
    latest_date = latest_row["date"]
    latest_nav = float(latest_row["nav"])

    target_date = latest_date - pd.Timedelta(days=365)
    base_candidates = nav_dataframe[nav_dataframe["date"] <= target_date]

    if base_candidates.empty:
        base_nav = float(nav_dataframe.iloc[0]["nav"])
    else:
        base_nav = float(base_candidates.iloc[-1]["nav"])

    if base_nav <= 0:
        return 0.0

    return (latest_nav / base_nav) - 1


def _calc_sharpe_ratio(nav_dataframe: pd.DataFrame) -> float:
    """计算夏普比率。"""
    returns = nav_dataframe["nav"].pct_change().dropna()
    if returns.empty:
        return 0.0

    std_value = float(returns.std())
    if std_value == 0:
        return 0.0

    risk_free_daily = 0.02 / 252
    sharpe_ratio = ((float(returns.mean()) - risk_free_daily) / std_value) * np.sqrt(252)
    return float(sharpe_ratio)


def _calc_max_drawdown(nav_dataframe: pd.DataFrame) -> float:
    """计算最大回撤（小数，通常为负数）。"""
    nav_series = nav_dataframe["nav"]
    rolling_max = nav_series.cummax()
    drawdown_series = (nav_series / rolling_max) - 1
    return float(drawdown_series.min())


def _build_fund_position_payload(
    holding_dataframe: pd.DataFrame,
    stock_name_column: str,
    stock_ratio_column: str,
    stock_code_column: str | None,
) -> list[dict[str, Any]]:
    normalized = holding_dataframe.copy()

    normalized[stock_name_column] = normalized[stock_name_column].astype(str).str.strip()
    normalized[stock_ratio_column] = pd.to_numeric(normalized[stock_ratio_column], errors="coerce")

    if stock_code_column is not None and stock_code_column in normalized.columns:
        normalized[stock_code_column] = normalized[stock_code_column].astype(str).str.strip()

    normalized = normalized.dropna(subset=[stock_name_column, stock_ratio_column])
    normalized = normalized[normalized[stock_name_column] != ""]

    if normalized.empty:
        return []

    normalized = normalized.sort_values(by=stock_ratio_column, ascending=False).head(_FUND_HOLDING_TOP_LIMIT)

    payload: list[dict[str, Any]] = []
    for _, row in normalized.iterrows():
        ratio_value = float(row[stock_ratio_column])
        position_item = {
            "stockName": str(row[stock_name_column]),
            "positionRatio": round(ratio_value, 4),
        }

        if stock_code_column is not None and stock_code_column in normalized.columns:
            position_item["stockCode"] = str(row[stock_code_column])

        payload.append(position_item)

    return payload


def _build_fund_industry_payload(
    holding_dataframe: pd.DataFrame,
    industry_column: str,
    stock_ratio_column: str,
) -> list[dict[str, Any]]:
    normalized = holding_dataframe[[industry_column, stock_ratio_column]].copy()
    normalized[industry_column] = normalized[industry_column].astype(str).str.strip()
    normalized[stock_ratio_column] = pd.to_numeric(normalized[stock_ratio_column], errors="coerce")

    normalized = normalized.dropna(subset=[industry_column, stock_ratio_column])
    normalized = normalized[normalized[industry_column] != ""]

    if normalized.empty:
        return []

    grouped = (
        normalized.groupby(industry_column, as_index=False)[stock_ratio_column]
        .sum()
        .sort_values(by=stock_ratio_column, ascending=False)
    )

    industry_payload = [
        {
            "name": str(row[industry_column]),
            "value": round(float(row[stock_ratio_column]), 4),
        }
        for _, row in grouped.iterrows()
    ]

    return industry_payload


def _load_fund_holding_distribution(fund_code: str) -> Dict[str, Any]:
    try:
        holding_dataframe = ak.fund_portfolio_hold_em(symbol=fund_code, date=datetime.now().year)
    except Exception:
        return {
            "positions": [],
            "industryDistribution": [],
            "message": _NO_HOLDING_PUBLIC_DATA_MESSAGE,
        }

    if holding_dataframe is None or holding_dataframe.empty:
        return {
            "positions": [],
            "industryDistribution": [],
            "message": _NO_HOLDING_PUBLIC_DATA_MESSAGE,
        }

    stock_name_column = _pick_first_existing_column(holding_dataframe, ["股票名称", "证券名称", "持仓名称"])
    stock_ratio_column = _pick_first_existing_column(holding_dataframe, ["占净值比例", "持仓占比", "持股占比"])
    stock_code_column = _pick_first_existing_column(holding_dataframe, ["股票代码", "证券代码", "持仓代码"])
    industry_column = _pick_first_existing_column(holding_dataframe, ["所属行业", "行业", "申万行业"])

    if stock_name_column is None or stock_ratio_column is None:
        return {
            "positions": [],
            "industryDistribution": [],
            "message": _NO_HOLDING_PUBLIC_DATA_MESSAGE,
        }

    positions = _build_fund_position_payload(
        holding_dataframe=holding_dataframe,
        stock_name_column=stock_name_column,
        stock_ratio_column=stock_ratio_column,
        stock_code_column=stock_code_column,
    )

    industry_distribution: list[dict[str, Any]] = []
    if industry_column is not None:
        industry_distribution = _build_fund_industry_payload(
            holding_dataframe=holding_dataframe,
            industry_column=industry_column,
            stock_ratio_column=stock_ratio_column,
        )

    message = ""
    if not positions:
        message = _NO_HOLDING_PUBLIC_DATA_MESSAGE

    return {
        "positions": positions,
        "industryDistribution": industry_distribution,
        "message": message,
    }


def get_fund_base_info(fund_code: str, include_ai_analysis: bool = True) -> Dict[str, Any]:
    """根据基金代码获取基础信息，字段命名严格对齐前端 FundBaseInfo。"""
    normalized_code = fund_code.strip()
    if not normalized_code:
        raise BusinessError("基金代码不能为空")

    nav_dataframe = _load_fund_nav_dataframe(normalized_code)

    latest_row = nav_dataframe.iloc[-1]
    latest_nav = float(latest_row["nav"])

    latest_daily_growth = latest_row["daily_growth_rate"]
    if pd.isna(latest_daily_growth):
        nav_change = nav_dataframe["nav"].pct_change().iloc[-1]
        latest_daily_growth = 0.0 if pd.isna(nav_change) else float(nav_change)
    else:
        latest_daily_growth = float(latest_daily_growth) / 100

    one_year_return = _calc_one_year_return(nav_dataframe)
    sharpe_ratio = _calc_sharpe_ratio(nav_dataframe)
    max_drawdown = _calc_max_drawdown(nav_dataframe)
    resolved_name = _get_fund_name(normalized_code)

    history: Dict[str, list[Any]] | None = None
    try:
        history = _build_history_payload(nav_dataframe)
    except Exception:
        history = None

    ai_analysis = ""
    if include_ai_analysis:
        ai_analysis = generate_fund_diagnosis(
            {
                "code": normalized_code,
                "name": resolved_name or f"基金{normalized_code}",
                "nav": round(latest_nav, 4),
                "dailyGrowthRate": round(float(latest_daily_growth), 6),
                "oneYearReturn": round(float(one_year_return), 6),
                "sharpeRatio": round(float(sharpe_ratio), 4),
                "maxDrawdown": round(float(max_drawdown), 6),
            }
        )

    fund_holding = _load_fund_holding_distribution(normalized_code)

    return {
        "code": normalized_code,
        "name": resolved_name or f"基金{normalized_code}",
        "nav": round(latest_nav, 4),
        "dailyGrowthRate": round(float(latest_daily_growth), 6),
        "oneYearReturn": round(float(one_year_return), 6),
        "sharpeRatio": round(float(sharpe_ratio), 4),
        "maxDrawdown": round(float(max_drawdown), 6),
        "history": history,
        "aiAnalysis": ai_analysis,
        "fundHolding": fund_holding,
    }
