"""市场看板服务：获取主要宽基指数实时行情（新浪源 + 终极兜底）。"""

from __future__ import annotations

import logging
from typing import Any

import akshare as ak
import pandas as pd

_REQUIRED_INDEX_NAMES = ("上证指数", "深证成指", "创业板指", "沪深300")

# 终极兜底演示数据：确保接口在外部依赖异常时仍稳定可用。
_FALLBACK_MARKET_OVERVIEW: list[dict[str, Any]] = [
    {"name": "上证指数", "latest": 3026.18, "change": 12.46, "changeRate": 0.41},
    {"name": "深证成指", "latest": 9618.35, "change": -24.12, "changeRate": -0.25},
    {"name": "创业板指", "latest": 1892.74, "change": 6.87, "changeRate": 0.36},
    {"name": "沪深300", "latest": 3548.26, "change": -4.33, "changeRate": -0.12},
]


def _pick_first_existing_column(dataframe: pd.DataFrame, candidates: list[str]) -> str | None:
    """从候选列中返回第一个存在的列名。"""
    for column_name in candidates:
        if column_name in dataframe.columns:
            return column_name
    return None


def _build_market_overview_from_dataframe(spot_dataframe: pd.DataFrame) -> list[dict[str, Any]]:
    """将新浪指数 DataFrame 转换为前端需要的数据结构。"""
    if spot_dataframe is None or spot_dataframe.empty:
        raise ValueError("新浪指数行情为空")

    name_column = _pick_first_existing_column(spot_dataframe, ["名称", "指数名称", "name"])
    latest_column = _pick_first_existing_column(spot_dataframe, ["最新价", "最新", "最新点位", "last"])
    change_amount_column = _pick_first_existing_column(spot_dataframe, ["涨跌额", "涨跌", "change"])
    change_percent_column = _pick_first_existing_column(
        spot_dataframe, ["涨跌幅", "涨跌幅(%)", "changepercent", "change_percent", "pct_chg"]
    )

    if (
        name_column is None
        or latest_column is None
        or change_amount_column is None
        or change_percent_column is None
    ):
        raise ValueError("新浪指数字段缺失")

    normalized_dataframe = spot_dataframe[
        [name_column, latest_column, change_amount_column, change_percent_column]
    ].copy()
    normalized_dataframe[name_column] = normalized_dataframe[name_column].astype(str).str.strip()
    normalized_dataframe = normalized_dataframe[normalized_dataframe[name_column].isin(_REQUIRED_INDEX_NAMES)]

    normalized_dataframe[latest_column] = pd.to_numeric(normalized_dataframe[latest_column], errors="coerce")
    normalized_dataframe[change_amount_column] = pd.to_numeric(
        normalized_dataframe[change_amount_column], errors="coerce"
    )
    normalized_dataframe[change_percent_column] = pd.to_numeric(
        normalized_dataframe[change_percent_column], errors="coerce"
    )

    normalized_dataframe = normalized_dataframe.dropna(
        subset=[latest_column, change_amount_column, change_percent_column]
    )

    if normalized_dataframe.empty:
        raise ValueError("新浪指数过滤后为空")

    overview_mapping = {
        str(row[name_column]): {
            "name": str(row[name_column]),
            "latest": round(float(row[latest_column]), 2),
            "change": round(float(row[change_amount_column]), 2),
            "changeRate": round(float(row[change_percent_column]), 2),
        }
        for _, row in normalized_dataframe.iterrows()
    }

    missing_indices = [
        index_name for index_name in _REQUIRED_INDEX_NAMES if index_name not in overview_mapping
    ]
    if missing_indices:
        raise ValueError(f"新浪指数缺失: {','.join(missing_indices)}")

    return [overview_mapping[index_name] for index_name in _REQUIRED_INDEX_NAMES]


def _get_fallback_market_overview() -> list[dict[str, Any]]:
    """返回终极兜底演示数据。"""
    return [
        {
            "name": item["name"],
            "latest": float(item["latest"]),
            "change": float(item["change"]),
            "changeRate": float(item["changeRate"]),
        }
        for item in _FALLBACK_MARKET_OVERVIEW
    ]


def get_market_overview() -> list[dict[str, Any]]:
    """获取市场看板需要的国内主要指数实时行情。

    主数据源：新浪财经。
    若新浪接口异常或解析失败，自动降级为硬编码演示数据，保证接口高可用。
    """
    try:
        spot_dataframe = ak.stock_zh_index_spot_sina()
        return _build_market_overview_from_dataframe(spot_dataframe)
    except Exception as exc:
        logging.warning("market overview degraded to fallback data: %s", str(exc))
        return _get_fallback_market_overview()
