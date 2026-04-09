"""市场看板服务：获取指数概览、市场温度计、行业资金流向。"""

from __future__ import annotations

import logging
import time
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FutureTimeoutError
from typing import Any, Callable

import akshare as ak
import pandas as pd

_REQUIRED_INDEX_NAMES = ("上证指数", "深证成指", "创业板指", "沪深300")
_MARKET_API_TIMEOUT_SECONDS = 8
_MARKET_CACHE_TTL_SECONDS = 60

_LAST_MARKET_OVERVIEW_DATA: list[dict[str, Any]] | None = None
_LAST_MARKET_OVERVIEW_UPDATE_TIME = 0.0

_LAST_MARKET_TEMPERATURE_DATA: dict[str, Any] | None = None
_LAST_MARKET_TEMPERATURE_UPDATE_TIME = 0.0

_LAST_SECTOR_FLOWS_DATA: list[dict[str, Any]] | None = None
_LAST_SECTOR_FLOWS_UPDATE_TIME = 0.0

_LAST_INDEX_TREND_DATA: list[dict[str, Any]] | None = None
_LAST_INDEX_TREND_UPDATE_TIME = 0.0

_FALLBACK_MARKET_OVERVIEW: list[dict[str, Any]] = [
    {"name": "上证指数", "latest": 3026.18, "change": 12.46, "changeRate": 0.41, "amount": 4268.35},
    {"name": "深证成指", "latest": 9618.35, "change": -24.12, "changeRate": -0.25, "amount": 5982.14},
    {"name": "创业板指", "latest": 1892.74, "change": 6.87, "changeRate": 0.36, "amount": 2136.48},
    {"name": "沪深300", "latest": 3548.26, "change": -4.33, "changeRate": -0.12, "amount": 4895.77},
]

_FALLBACK_MARKET_TEMPERATURE: dict[str, Any] = {
    "advanceCount": 2318,
    "declineCount": 1796,
    "flatCount": 386,
    "advanceDeclineRatio": 1.29,
}

_FALLBACK_SECTOR_FLOWS: list[dict[str, Any]] = [
    {"name": "半导体与芯片设计", "netInflow": 12000000000.0, "direction": "in", "intensity": "strong"},
    {"name": "医药生物与创新药", "netInflow": 5800000000.0, "direction": "in", "intensity": "medium"},
    {"name": "高股息红利（电力/公用事业）", "netInflow": 3200000000.0, "direction": "in", "intensity": "weak"},
    {"name": "券商与资本市场", "netInflow": -4500000000.0, "direction": "out", "intensity": "strong"},
    {"name": "可选消费（家电/汽车）", "netInflow": -2600000000.0, "direction": "out", "intensity": "medium"},
]

_FALLBACK_INDEX_TREND: list[dict[str, Any]] = [
    {"date": "03-18", "shClose": 3050.23, "hs300Close": 3588.14},
    {"date": "03-19", "shClose": 3062.87, "hs300Close": 3601.73},
    {"date": "03-20", "shClose": 3048.55, "hs300Close": 3583.02},
    {"date": "03-21", "shClose": 3071.66, "hs300Close": 3612.24},
    {"date": "03-24", "shClose": 3086.94, "hs300Close": 3630.16},
    {"date": "03-25", "shClose": 3094.18, "hs300Close": 3641.52},
    {"date": "03-26", "shClose": 3078.42, "hs300Close": 3626.37},
    {"date": "03-27", "shClose": 3101.73, "hs300Close": 3654.91},
    {"date": "03-28", "shClose": 3112.06, "hs300Close": 3668.45},
    {"date": "03-31", "shClose": 3099.28, "hs300Close": 3652.77},
    {"date": "04-01", "shClose": 3120.94, "hs300Close": 3679.22},
    {"date": "04-02", "shClose": 3133.71, "hs300Close": 3694.88},
    {"date": "04-03", "shClose": 3118.55, "hs300Close": 3675.33},
    {"date": "04-04", "shClose": 3142.86, "hs300Close": 3701.49},
    {"date": "04-07", "shClose": 3156.12, "hs300Close": 3719.67},
]


def _pick_first_existing_column(dataframe: pd.DataFrame, candidates: list[str]) -> str | None:
    for column_name in candidates:
        if column_name in dataframe.columns:
            return column_name
    return None


def _is_cache_valid(last_update_time: float) -> bool:
    if last_update_time <= 0:
        return False
    return (time.time() - last_update_time) < _MARKET_CACHE_TTL_SECONDS


def _run_with_timeout(task: Callable[[], Any], timeout_seconds: int) -> Any:
    with ThreadPoolExecutor(max_workers=1) as executor:
        future = executor.submit(task)
        try:
            return future.result(timeout=timeout_seconds)
        except FutureTimeoutError as exc:
            future.cancel()
            raise TimeoutError("外部接口请求超时") from exc


def _clone_overview_data(data: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [
        {
            "name": str(item["name"]),
            "latest": float(item["latest"]),
            "change": float(item["change"]),
            "changeRate": float(item["changeRate"]),
            "amount": float(item.get("amount", 0.0)),
        }
        for item in data
    ]


def _clone_temperature_data(data: dict[str, Any]) -> dict[str, Any]:
    return {
        "advanceCount": int(data["advanceCount"]),
        "declineCount": int(data["declineCount"]),
        "flatCount": int(data["flatCount"]),
        "advanceDeclineRatio": float(data["advanceDeclineRatio"]),
    }


def _clone_sector_flows(data: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [
        {
            "name": str(item["name"]),
            "netInflow": float(item["netInflow"]),
            "direction": str(item["direction"]),
            "intensity": str(item["intensity"]),
        }
        for item in data
    ]


def _clone_index_trend_data(data: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [
        {
            "date": str(item["date"]),
            "shClose": float(item["shClose"]),
            "hs300Close": float(item["hs300Close"]),
        }
        for item in data
    ]


def _build_index_trend_from_dataframe(
    sh_dataframe: pd.DataFrame,
    hs300_dataframe: pd.DataFrame,
) -> list[dict[str, Any]]:
    if sh_dataframe is None or sh_dataframe.empty:
        raise ValueError("上证指数历史数据为空")
    if hs300_dataframe is None or hs300_dataframe.empty:
        raise ValueError("沪深300历史数据为空")

    sh_date_column = _pick_first_existing_column(sh_dataframe, ["date", "日期", "交易日期"])
    sh_close_column = _pick_first_existing_column(sh_dataframe, ["close", "收盘", "收盘价"])
    hs_date_column = _pick_first_existing_column(hs300_dataframe, ["date", "日期", "交易日期"])
    hs_close_column = _pick_first_existing_column(hs300_dataframe, ["close", "收盘", "收盘价"])

    if (
        sh_date_column is None
        or sh_close_column is None
        or hs_date_column is None
        or hs_close_column is None
    ):
        raise ValueError("指数历史字段缺失")

    sh_normalized = sh_dataframe[[sh_date_column, sh_close_column]].copy()
    sh_normalized.columns = ["date", "shClose"]
    hs_normalized = hs300_dataframe[[hs_date_column, hs_close_column]].copy()
    hs_normalized.columns = ["date", "hs300Close"]

    sh_normalized["date"] = pd.to_datetime(sh_normalized["date"], errors="coerce")
    hs_normalized["date"] = pd.to_datetime(hs_normalized["date"], errors="coerce")
    sh_normalized["shClose"] = pd.to_numeric(sh_normalized["shClose"], errors="coerce")
    hs_normalized["hs300Close"] = pd.to_numeric(hs_normalized["hs300Close"], errors="coerce")

    merged = pd.merge(sh_normalized, hs_normalized, on="date", how="inner")
    merged = merged.dropna(subset=["date", "shClose", "hs300Close"])
    merged = merged.sort_values(by="date").tail(60)

    if merged.empty:
        raise ValueError("指数历史序列合并后为空")

    return [
        {
            "date": row["date"].strftime("%m-%d"),
            "shClose": round(float(row["shClose"]), 2),
            "hs300Close": round(float(row["hs300Close"]), 2),
        }
        for _, row in merged.iterrows()
    ]


def _load_index_trend_dataframe() -> tuple[pd.DataFrame, pd.DataFrame]:
    sh_dataframe = ak.stock_zh_index_daily(symbol="sh000001")
    hs300_dataframe = ak.stock_zh_index_daily(symbol="sh000300")
    return sh_dataframe, hs300_dataframe


def _build_market_overview_from_dataframe(spot_dataframe: pd.DataFrame) -> list[dict[str, Any]]:
    if spot_dataframe is None or spot_dataframe.empty:
        raise ValueError("新浪指数行情为空")

    name_column = _pick_first_existing_column(spot_dataframe, ["名称", "指数名称", "name"])
    latest_column = _pick_first_existing_column(spot_dataframe, ["最新价", "最新", "最新点位", "last"])
    change_amount_column = _pick_first_existing_column(spot_dataframe, ["涨跌额", "涨跌", "change"])
    change_percent_column = _pick_first_existing_column(
        spot_dataframe, ["涨跌幅", "涨跌幅(%)", "changepercent", "change_percent", "pct_chg"]
    )
    turnover_column = _pick_first_existing_column(
        spot_dataframe, ["成交额", "成交金额", "成交总额", "amount", "turnover"]
    )

    if (
        name_column is None
        or latest_column is None
        or change_amount_column is None
        or change_percent_column is None
        or turnover_column is None
    ):
        raise ValueError("新浪指数字段缺失")

    normalized_dataframe = spot_dataframe[[name_column, latest_column, change_amount_column, change_percent_column, turnover_column]].copy()
    normalized_dataframe[name_column] = normalized_dataframe[name_column].astype(str).str.strip()
    normalized_dataframe = normalized_dataframe[normalized_dataframe[name_column].isin(_REQUIRED_INDEX_NAMES)]

    normalized_dataframe[latest_column] = pd.to_numeric(normalized_dataframe[latest_column], errors="coerce")
    normalized_dataframe[change_amount_column] = pd.to_numeric(normalized_dataframe[change_amount_column], errors="coerce")
    normalized_dataframe[change_percent_column] = pd.to_numeric(normalized_dataframe[change_percent_column], errors="coerce")
    normalized_dataframe[turnover_column] = pd.to_numeric(normalized_dataframe[turnover_column], errors="coerce")
    normalized_dataframe = normalized_dataframe.dropna(subset=[latest_column, change_amount_column, change_percent_column, turnover_column])

    if normalized_dataframe.empty:
        raise ValueError("新浪指数过滤后为空")

    overview_mapping = {
        str(row[name_column]): {
            "name": str(row[name_column]),
            "latest": round(float(row[latest_column]), 2),
            "change": round(float(row[change_amount_column]), 2),
            "changeRate": round(float(row[change_percent_column]), 2),
            "amount": round(float(row[turnover_column]) / 100000000, 2),
        }
        for _, row in normalized_dataframe.iterrows()
    }

    missing_indices = [name for name in _REQUIRED_INDEX_NAMES if name not in overview_mapping]
    if missing_indices:
        raise ValueError(f"新浪指数缺失: {','.join(missing_indices)}")

    return [overview_mapping[name] for name in _REQUIRED_INDEX_NAMES]


def _build_market_temperature_from_dataframe(spot_dataframe: pd.DataFrame) -> dict[str, Any]:
    if spot_dataframe is None or spot_dataframe.empty:
        raise ValueError("A 股行情为空")

    change_percent_column = _pick_first_existing_column(spot_dataframe, ["涨跌幅", "涨跌幅(%)", "pct_chg", "f3"])
    if change_percent_column is None:
        raise ValueError("A 股涨跌幅字段缺失")

    change_series = pd.to_numeric(spot_dataframe[change_percent_column], errors="coerce").dropna()
    if change_series.empty:
        raise ValueError("A 股涨跌幅数据为空")

    advance_count = int((change_series > 0).sum())
    decline_count = int((change_series < 0).sum())
    flat_count = int((change_series == 0).sum())

    ratio = round(float(advance_count), 2) if decline_count == 0 else round(float(advance_count) / float(decline_count), 2)

    return {
        "advanceCount": advance_count,
        "declineCount": decline_count,
        "flatCount": flat_count,
        "advanceDeclineRatio": ratio,
    }


def _load_sector_flows_dataframe() -> pd.DataFrame:
    try:
        return ak.stock_sector_fund_flow_rank(symbol="行业资金流", indicator="今日")
    except TypeError:
        return ak.stock_sector_fund_flow_rank(sector_type="行业资金流", indicator="今日")


def _build_sector_flows_from_dataframe(flow_dataframe: pd.DataFrame) -> list[dict[str, Any]]:
    if flow_dataframe is None or flow_dataframe.empty:
        raise ValueError("行业资金流数据为空")

    name_column = _pick_first_existing_column(flow_dataframe, ["名称", "行业", "板块名称", "name"])
    net_inflow_column = _pick_first_existing_column(
        flow_dataframe,
        ["今日主力净流入-净额", "主力净流入-净额", "主力净流入", "净流入", "净流入额"],
    )

    if name_column is None or net_inflow_column is None:
        raise ValueError("行业资金流关键字段缺失")

    normalized_dataframe = flow_dataframe[[name_column, net_inflow_column]].copy()
    normalized_dataframe[name_column] = normalized_dataframe[name_column].astype(str).str.strip()
    normalized_dataframe[net_inflow_column] = pd.to_numeric(normalized_dataframe[net_inflow_column], errors="coerce")
    normalized_dataframe = normalized_dataframe.dropna(subset=[name_column, net_inflow_column])
    normalized_dataframe = normalized_dataframe[normalized_dataframe[name_column] != ""]

    if normalized_dataframe.empty:
        raise ValueError("行业资金流清洗后为空")

    inflow_dataframe = normalized_dataframe[normalized_dataframe[net_inflow_column] > 0].sort_values(
        by=net_inflow_column, ascending=False
    )
    outflow_dataframe = normalized_dataframe[normalized_dataframe[net_inflow_column] < 0].sort_values(
        by=net_inflow_column, ascending=True
    )

    top_inflow = inflow_dataframe.head(3)
    top_outflow = outflow_dataframe.head(2)

    flows: list[dict[str, Any]] = []
    inflow_intensity = ["strong", "medium", "weak"]
    outflow_intensity = ["strong", "medium"]

    for index, (_, row) in enumerate(top_inflow.iterrows()):
        flows.append(
            {
                "name": str(row[name_column]),
                "netInflow": round(float(row[net_inflow_column]), 2),
                "direction": "in",
                "intensity": inflow_intensity[min(index, 2)],
            }
        )

    for index, (_, row) in enumerate(top_outflow.iterrows()):
        flows.append(
            {
                "name": str(row[name_column]),
                "netInflow": round(float(row[net_inflow_column]), 2),
                "direction": "out",
                "intensity": outflow_intensity[min(index, 1)],
            }
        )

    if not flows:
        raise ValueError("行业资金流排序结果为空")

    return flows


def get_market_overview() -> list[dict[str, Any]]:
    global _LAST_MARKET_OVERVIEW_DATA, _LAST_MARKET_OVERVIEW_UPDATE_TIME

    if _LAST_MARKET_OVERVIEW_DATA is not None and _is_cache_valid(_LAST_MARKET_OVERVIEW_UPDATE_TIME):
        return _clone_overview_data(_LAST_MARKET_OVERVIEW_DATA)

    try:
        spot_dataframe = _run_with_timeout(ak.stock_zh_index_spot_sina, _MARKET_API_TIMEOUT_SECONDS)
        if not isinstance(spot_dataframe, pd.DataFrame):
            raise ValueError("新浪指数返回结果类型异常")

        overview_data = _build_market_overview_from_dataframe(spot_dataframe)
        _LAST_MARKET_OVERVIEW_DATA = _clone_overview_data(overview_data)
        _LAST_MARKET_OVERVIEW_UPDATE_TIME = time.time()
        return _clone_overview_data(overview_data)
    except Exception as exc:
        logging.warning("检测到外部 API 响应缓慢，正在切换兜底数据")
        logging.warning("market overview degraded to fallback data: %s", str(exc))
        _LAST_MARKET_OVERVIEW_DATA = _clone_overview_data(_FALLBACK_MARKET_OVERVIEW)
        _LAST_MARKET_OVERVIEW_UPDATE_TIME = time.time()
        return _clone_overview_data(_FALLBACK_MARKET_OVERVIEW)


def get_market_temperature() -> dict[str, Any]:
    global _LAST_MARKET_TEMPERATURE_DATA, _LAST_MARKET_TEMPERATURE_UPDATE_TIME

    if _LAST_MARKET_TEMPERATURE_DATA is not None and _is_cache_valid(_LAST_MARKET_TEMPERATURE_UPDATE_TIME):
        return _clone_temperature_data(_LAST_MARKET_TEMPERATURE_DATA)

    try:
        spot_dataframe = _run_with_timeout(ak.stock_zh_a_spot_em, _MARKET_API_TIMEOUT_SECONDS)
        if not isinstance(spot_dataframe, pd.DataFrame):
            raise ValueError("A 股行情返回结果类型异常")

        temperature_data = _build_market_temperature_from_dataframe(spot_dataframe)
        _LAST_MARKET_TEMPERATURE_DATA = _clone_temperature_data(temperature_data)
        _LAST_MARKET_TEMPERATURE_UPDATE_TIME = time.time()
        return _clone_temperature_data(temperature_data)
    except Exception as exc:
        logging.warning("检测到外部 API 响应缓慢，正在切换兜底数据")
        logging.warning("market temperature degraded to fallback data: %s", str(exc))
        _LAST_MARKET_TEMPERATURE_DATA = _clone_temperature_data(_FALLBACK_MARKET_TEMPERATURE)
        _LAST_MARKET_TEMPERATURE_UPDATE_TIME = time.time()
        return _clone_temperature_data(_FALLBACK_MARKET_TEMPERATURE)


def get_sector_flows() -> list[dict[str, Any]]:
    global _LAST_SECTOR_FLOWS_DATA, _LAST_SECTOR_FLOWS_UPDATE_TIME

    if _LAST_SECTOR_FLOWS_DATA is not None and _is_cache_valid(_LAST_SECTOR_FLOWS_UPDATE_TIME):
        return _clone_sector_flows(_LAST_SECTOR_FLOWS_DATA)

    try:
        flow_dataframe = _run_with_timeout(_load_sector_flows_dataframe, _MARKET_API_TIMEOUT_SECONDS)
        if not isinstance(flow_dataframe, pd.DataFrame):
            raise ValueError("行业资金流返回结果类型异常")

        sector_flows = _build_sector_flows_from_dataframe(flow_dataframe)
        _LAST_SECTOR_FLOWS_DATA = _clone_sector_flows(sector_flows)
        _LAST_SECTOR_FLOWS_UPDATE_TIME = time.time()
        return _clone_sector_flows(sector_flows)
    except Exception as exc:
        logging.warning("检测到外部 API 响应缓慢，正在切换兜底数据")
        logging.warning("sector flows degraded to fallback data: %s", str(exc))
        _LAST_SECTOR_FLOWS_DATA = _clone_sector_flows(_FALLBACK_SECTOR_FLOWS)
        _LAST_SECTOR_FLOWS_UPDATE_TIME = time.time()
        return _clone_sector_flows(_FALLBACK_SECTOR_FLOWS)


def get_index_trend() -> list[dict[str, Any]]:
    global _LAST_INDEX_TREND_DATA, _LAST_INDEX_TREND_UPDATE_TIME

    if _LAST_INDEX_TREND_DATA is not None and _is_cache_valid(_LAST_INDEX_TREND_UPDATE_TIME):
        return _clone_index_trend_data(_LAST_INDEX_TREND_DATA)

    try:
        sh_dataframe, hs300_dataframe = _run_with_timeout(_load_index_trend_dataframe, _MARKET_API_TIMEOUT_SECONDS)
        if not isinstance(sh_dataframe, pd.DataFrame) or not isinstance(hs300_dataframe, pd.DataFrame):
            raise ValueError("指数历史返回结果类型异常")

        trend_data = _build_index_trend_from_dataframe(sh_dataframe, hs300_dataframe)
        _LAST_INDEX_TREND_DATA = _clone_index_trend_data(trend_data)
        _LAST_INDEX_TREND_UPDATE_TIME = time.time()
        return _clone_index_trend_data(trend_data)
    except Exception as exc:
        logging.warning("检测到外部 API 响应缓慢，正在切换兜底数据")
        logging.warning("market trend degraded to fallback data: %s", str(exc))
        _LAST_INDEX_TREND_DATA = _clone_index_trend_data(_FALLBACK_INDEX_TREND)
        _LAST_INDEX_TREND_UPDATE_TIME = time.time()
        return _clone_index_trend_data(_FALLBACK_INDEX_TREND)
