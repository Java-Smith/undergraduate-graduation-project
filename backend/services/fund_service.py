"""基金数据服务：对接 AKShare 获取基金基础信息与历史净值序列。"""

from __future__ import annotations

import json
import logging
import os
import time
from datetime import datetime
from typing import Any, Dict

import akshare as ak
import numpy as np
import pandas as pd

from services.llm_service import generate_fund_diagnosis
from utils.exceptions import BusinessError, ExternalAPIError

_FUND_NAME_CACHE_TTL_SECONDS = 60 * 30
_FUND_HISTORY_MONTHS = 6
_FUND_HOLDING_TOP_LIMIT = 10
_METRIC_WINDOW_DAYS = 365
_FUND_DETAIL_CACHE_SCHEMA_VERSION = 7
_CACHE_TTL_SECONDS = 12 * 3600
_NO_HOLDING_PUBLIC_DATA_MESSAGE = "暂无持仓公开数据"
_CACHE_ROOT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "cache")
_FUND_DETAIL_CACHE_DIR = os.path.join(_CACHE_ROOT_DIR, "fund_details")
os.makedirs(_FUND_DETAIL_CACHE_DIR, exist_ok=True)
_FUND_NAME_CACHE: Dict[str, Any] = {
    "mapping": {},
    "loaded_at": 0.0,
}
logger = logging.getLogger(__name__)

# 明星股行业兜底映射：优先保证基金分析页演示效果稳定可用
MOCK_INDUSTRY_MAP: dict[str, str] = {
    # 互联网 / 平台经济
    "00700": "互联网",
    "腾讯控股": "互联网",
    "腾讯": "互联网",
    "09988": "互联网",
    "阿里巴巴-W": "互联网",
    "阿里巴巴": "互联网",
    "09618": "互联网",
    "京东集团-SW": "互联网",
    "京东": "互联网",
    "03690": "互联网",
    "美团-W": "互联网",
    "美团": "互联网",
    "09888": "互联网",
    "百度集团-SW": "互联网",
    "百度": "互联网",
    "09999": "互联网",
    "网易-S": "互联网",
    "网易": "互联网",
    "02382": "互联网",
    "舜宇光学科技": "消费电子",

    # 白酒 / 消费
    "600519": "白酒",
    "贵州茅台": "白酒",
    "000858": "白酒",
    "五粮液": "白酒",
    "000568": "白酒",
    "泸州老窖": "白酒",
    "600809": "白酒",
    "山西汾酒": "白酒",
    "000596": "白酒",
    "古井贡酒": "白酒",
    "603589": "白酒",
    "口子窖": "白酒",
    "600702": "白酒",
    "舍得酒业": "白酒",
    "603369": "白酒",
    "今世缘": "白酒",
    "600887": "食品饮料",
    "伊利股份": "食品饮料",
    "000729": "食品饮料",
    "燕京啤酒": "食品饮料",
    "603288": "调味品",
    "海天味业": "调味品",
    "002304": "家居用品",
    "洋河股份": "白酒",

    # 医药 / 医疗
    "300760": "医疗服务",
    "迈瑞医疗": "医疗服务",
    "603259": "生物医药",
    "药明康德": "生物医药",
    "600276": "化学制药",
    "恒瑞医药": "化学制药",
    "300015": "医疗服务",
    "爱尔眼科": "医疗服务",
    "600196": "医疗器械",
    "复星医药": "医疗器械",
    "300347": "医疗器械",
    "泰格医药": "医疗器械",

    # 新能源 / 电车 / 光伏
    "300750": "锂电池",
    "宁德时代": "锂电池",
    "002594": "新能源汽车",
    "比亚迪": "新能源汽车",
    "601012": "光伏设备",
    "隆基绿能": "光伏设备",
    "300274": "光伏设备",
    "阳光电源": "光伏设备",
    "002459": "锂电池",
    "晶澳科技": "光伏设备",
    "688223": "光伏设备",
    "晶科能源": "光伏设备",
    "300014": "锂电池",
    "亿纬锂能": "锂电池",
    "603799": "光伏设备",
    "华友钴业": "新能源材料",

    # 半导体 / 电子
    "688981": "半导体",
    "中芯国际": "半导体",
    "00981": "半导体",
    "603986": "半导体",
    "兆易创新": "半导体",
    "688111": "半导体",
    "金山办公": "软件服务",
    "002371": "消费电子",
    "北方华创": "半导体",
    "603501": "半导体",
    "韦尔股份": "半导体",
    "002475": "消费电子",
    "立讯精密": "消费电子",
    "300308": "消费电子",
    "中际旭创": "通信设备",
    "300502": "通信设备",
    "新易盛": "通信设备",

    # 金融
    "600036": "银行",
    "招商银行": "银行",
    "601318": "保险",
    "中国平安": "保险",
    "601166": "银行",
    "兴业银行": "银行",
    "600030": "证券",
    "中信证券": "证券",
    "300059": "证券",
    "东方财富": "证券",

    # 能源 / 周期 / 资源
    "600938": "石油石化",
    "中国海油": "石油石化",
    "00883": "石油石化",
    "中国海洋石油": "石油石化",
    "601857": "石油石化",
    "中国石油": "石油石化",
    "600028": "石油石化",
    "中国石化": "石油石化",
    "601088": "煤炭",
    "中国神华": "煤炭",
    "601899": "有色金属",
    "紫金矿业": "有色金属",
    "603993": "有色金属",
    "洛阳钼业": "有色金属",

    # 消费服务 / 传媒 / 物流
    "09987": "餐饮",
    "百胜中国": "餐饮",
    "06169": "餐饮",
    "百胜中国-S": "餐饮",
    "002027": "传媒",
    "分众传媒": "传媒",
    "300413": "传媒",
    "芒果超媒": "传媒",
    "002352": "物流",
    "顺丰控股": "物流",
    "601021": "物流",
    "春秋航空": "航空运输",
    "600029": "航空运输",
    "南方航空": "航空运输",
    "601111": "航空运输",
    "中国国航": "航空运输",

    # 家电 / 制造 / 地产链
    "000333": "家电",
    "美的集团": "家电",
    "000651": "家电",
    "格力电器": "家电",
    "600690": "家电",
    "海尔智家": "家电",
    "002415": "安防设备",
    "海康威视": "安防设备",
    "002236": "安防设备",
    "大华股份": "安防设备",
    "600048": "房地产",
    "保利发展": "房地产",
    "001979": "房地产",
    "招商蛇口": "房地产",
}


def _resolve_fund_detail_cache_path(fund_code: str) -> str:
    """返回基金详情本地缓存文件路径。"""
    return os.path.join(_FUND_DETAIL_CACHE_DIR, f"{fund_code}.json")


def _should_enable_fund_detail_file_cache() -> bool:
    """开发期默认开启本地文件缓存，可通过环境变量关闭。"""
    cache_toggle = str(os.environ.get("ENABLE_FUND_FILE_CACHE", "1")).strip().lower()
    if cache_toggle in {"0", "false", "off", "no"}:
        return False

    flask_env = str(os.environ.get("FLASK_ENV", "development")).strip().lower()
    return flask_env in {"", "development", "dev", "local", "testing", "test", "debug"}


def _load_fund_detail_from_file_cache(fund_code: str) -> Dict[str, Any] | None:
    """从本地文件缓存读取基金详情。"""
    cache_file_path = _resolve_fund_detail_cache_path(fund_code)
    if not os.path.exists(cache_file_path):
        return None

    try:
        modified_at = os.path.getmtime(cache_file_path)
    except Exception:
        return None

    if (time.time() - modified_at) >= _CACHE_TTL_SECONDS:
        return None

    try:
        with open(cache_file_path, "r", encoding="utf-8") as cache_file:
            cached_data = json.load(cache_file)
    except Exception:
        return None

    if not isinstance(cached_data, dict):
        return None

    metric_window = cached_data.get("metricWindow")
    if not isinstance(metric_window, dict):
        return None

    if cached_data.get("cacheSchemaVersion") != _FUND_DETAIL_CACHE_SCHEMA_VERSION:
        return None

    if metric_window.get("source") != "daily_return_cumprod":
        return None

    if metric_window.get("riskSource") != "daily_return_cumprod":
        return None

    print(f"[Cache Hit] 从本地缓存读取基金 {fund_code} 详情")
    return cached_data


def _save_fund_detail_to_file_cache(fund_code: str, fund_data: Dict[str, Any]) -> None:
    """将基金详情写入本地文件缓存。"""
    cache_file_path = _resolve_fund_detail_cache_path(fund_code)
    try:
        with open(cache_file_path, "w", encoding="utf-8") as cache_file:
            json.dump(fund_data, cache_file, ensure_ascii=False, indent=2)
    except Exception:
        return


def _pick_first_existing_column(dataframe: pd.DataFrame, candidates: list[str]) -> str | None:
    """从候选列中挑选第一个存在的列名。"""
    for column_name in candidates:
        if column_name in dataframe.columns:
            return column_name
    return None


def _to_numeric_series(series: pd.Series) -> pd.Series:
    """将带百分号/千分位的序列安全转为数值。"""
    return pd.to_numeric(
        series.astype(str).str.replace("%", "", regex=False).str.replace(",", "", regex=False),
        errors="coerce",
    )


def _load_cumulative_return_dataframe(fund_code: str) -> pd.DataFrame:
    """拉取累计收益率走势，优先用于对齐平台阶段涨幅与回撤口径。"""
    try:
        raw_dataframe = ak.fund_open_fund_info_em(symbol=fund_code, indicator="累计收益率走势")
    except Exception as exc:
        raise ExternalAPIError("AKShare 累计收益率服务调用失败，请稍后重试") from exc

    if raw_dataframe is None or raw_dataframe.empty:
        raise ExternalAPIError("基金累计收益率数据为空")

    date_column = _pick_first_existing_column(raw_dataframe, ["净值日期", "日期", "date", "x"])
    return_column = _pick_first_existing_column(
        raw_dataframe,
        ["累计收益率", "收益率", "累计收益", "value", "y", "cumulative_return"],
    )
    if date_column is None or return_column is None:
        raise ExternalAPIError("基金累计收益率字段异常")

    dataframe = raw_dataframe.copy()
    dataframe["date"] = pd.to_datetime(dataframe[date_column], errors="coerce")
    dataframe["cumulative_return"] = _to_numeric_series(dataframe[return_column]) / 100
    dataframe["metric_nav"] = 1 + dataframe["cumulative_return"]
    dataframe = dataframe[["date", "cumulative_return", "metric_nav"]].dropna(
        subset=["date", "cumulative_return", "metric_nav"]
    )
    dataframe = dataframe[dataframe["metric_nav"] > 0]
    dataframe = dataframe.sort_values(by="date").reset_index(drop=True)
    if dataframe.empty:
        raise ExternalAPIError("基金累计收益率数据为空")

    return dataframe


def _load_fund_nav_dataframe(fund_code: str) -> pd.DataFrame:
    """拉取并标准化基金净值数据；单位净值用于展示，日收益率用于构建虚拟复权净值并计算指标。"""
    try:
        raw_dataframe = ak.fund_open_fund_info_em(symbol=fund_code, indicator="单位净值走势")
    except Exception as exc:
        raise ExternalAPIError("AKShare 服务调用失败，请稍后重试") from exc

    if raw_dataframe is None or raw_dataframe.empty:
        raise BusinessError("未查询到该基金数据，请检查基金代码")

    date_column = _pick_first_existing_column(raw_dataframe, ["净值日期", "日期", "date"])
    nav_column = _pick_first_existing_column(raw_dataframe, ["单位净值", "净值", "nav"])
    daily_growth_column = _pick_first_existing_column(
        raw_dataframe, ["日增长率", "日增长率(%)", "净值涨跌幅", "涨跌幅", "dailyGrowthRate", "daily_return"]
    )

    if date_column is None or nav_column is None:
        raise ExternalAPIError("基金数据字段异常，请稍后重试")

    dataframe = raw_dataframe.copy()
    dataframe["date"] = pd.to_datetime(dataframe[date_column], errors="coerce")
    dataframe["nav"] = _to_numeric_series(dataframe[nav_column])

    if daily_growth_column is not None:
        dataframe["daily_growth_rate"] = _to_numeric_series(dataframe[daily_growth_column])
    else:
        dataframe["daily_growth_rate"] = np.nan

    dataframe["daily_return"] = dataframe["daily_growth_rate"] / 100
    dataframe = dataframe[["date", "nav", "daily_growth_rate", "daily_return"]].dropna(subset=["date", "nav"])
    dataframe = dataframe.sort_values(by="date").reset_index(drop=True)

    if dataframe.empty:
        raise BusinessError("基金净值数据为空，请稍后重试")

    try:
        cumulative_return_dataframe = _load_cumulative_return_dataframe(fund_code)
        dataframe = dataframe.merge(cumulative_return_dataframe, on="date", how="left", suffixes=("", "_ret"))
    except Exception as exc:
        logger.warning("累计收益率抓取失败，仅影响展示辅助字段，核心指标继续使用日收益率复利口径 code=%s, error=%s", fund_code, str(exc))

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


def _extract_latest_quarter_holding_dataframe(
    holding_dataframe: pd.DataFrame,
) -> tuple[pd.DataFrame, str]:
    """仅保留最新季度的持仓明细，避免同一年多季度数据混合。"""
    quarter_column = _pick_first_existing_column(holding_dataframe, ["季度", "报告期", "quarter"])
    if quarter_column is None or quarter_column not in holding_dataframe.columns:
        return holding_dataframe.copy(), ""

    normalized = holding_dataframe.copy()
    normalized[quarter_column] = normalized[quarter_column].astype(str).str.strip()
    normalized = normalized[normalized[quarter_column] != ""]
    if normalized.empty:
        return holding_dataframe.copy(), ""

    latest_quarter_label = str(normalized[quarter_column].drop_duplicates().tolist()[-1]).strip()
    filtered = normalized[normalized[quarter_column] == latest_quarter_label].copy()
    if filtered.empty:
        return holding_dataframe.copy(), latest_quarter_label

    simplified_quarter_label = latest_quarter_label.replace("股票投资明细", "").strip()
    return filtered.reset_index(drop=True), simplified_quarter_label


def _build_history_payload(nav_dataframe: pd.DataFrame) -> Dict[str, list[Any]] | None:
    """将最近 6 个自然月单位净值数据标准化为前端折线图序列。"""
    if nav_dataframe.empty:
        return None

    latest_date = pd.to_datetime(nav_dataframe.iloc[-1]["date"], errors="coerce")
    if pd.isna(latest_date):
        return None

    start_date = latest_date - pd.DateOffset(months=_FUND_HISTORY_MONTHS)
    trimmed_dataframe = nav_dataframe[nav_dataframe["date"] >= start_date].copy()
    if trimmed_dataframe.empty:
        trimmed_dataframe = nav_dataframe.copy()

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


def _filter_nav_dataframe_by_months(nav_dataframe: pd.DataFrame, months: int) -> pd.DataFrame:
    """截取最近 N 个自然月净值窗口，并强制保证日期升序。"""
    if nav_dataframe.empty:
        return nav_dataframe.copy()

    sorted_dataframe = nav_dataframe.copy()
    sorted_dataframe["date"] = pd.to_datetime(sorted_dataframe["date"], errors="coerce")
    sorted_dataframe = sorted_dataframe.dropna(subset=["date"]).sort_values(by="date").reset_index(drop=True)
    if sorted_dataframe.empty:
        return sorted_dataframe

    latest_date = pd.to_datetime(sorted_dataframe.iloc[-1]["date"], errors="coerce")
    if pd.isna(latest_date):
        return sorted_dataframe

    start_date = latest_date - pd.DateOffset(months=months)
    filtered_dataframe = sorted_dataframe[sorted_dataframe["date"] >= start_date].copy()
    if len(filtered_dataframe) >= 2:
        return filtered_dataframe.reset_index(drop=True)

    return sorted_dataframe


def _filter_nav_dataframe_by_days(nav_dataframe: pd.DataFrame, days: int) -> pd.DataFrame:
    """截取最近 N 个自然日净值窗口，并强制保证日期升序。"""
    if nav_dataframe.empty:
        return nav_dataframe.copy()

    sorted_dataframe = nav_dataframe.copy()
    sorted_dataframe["date"] = pd.to_datetime(sorted_dataframe["date"], errors="coerce")
    sorted_dataframe = sorted_dataframe.dropna(subset=["date"]).sort_values(by="date").reset_index(drop=True)
    if sorted_dataframe.empty:
        return sorted_dataframe

    latest_date = pd.to_datetime(sorted_dataframe.iloc[-1]["date"], errors="coerce")
    if pd.isna(latest_date):
        return sorted_dataframe

    start_date = latest_date - pd.Timedelta(days=days)
    filtered_dataframe = sorted_dataframe[sorted_dataframe["date"] >= start_date].copy()
    if len(filtered_dataframe) >= 2:
        return filtered_dataframe.reset_index(drop=True)

    return sorted_dataframe


def _build_metric_window_payload(
    nav_dataframe: pd.DataFrame,
    source: str = "daily_return_cumprod",
    source_label: str | None = None,
    risk_source: str = "daily_return_cumprod",
    risk_source_label: str = "日收益率复利累乘虚拟复权净值风险口径",
) -> dict[str, Any]:
    """生成指标计算窗口说明，供前端展示和 AI 上下文使用。"""
    if nav_dataframe.empty:
        return {
            "type": "one_year",
            "label": "近一年",
            "startDate": "",
            "endDate": "",
            "tradingDays": 0,
            "source": source,
            "sourceLabel": source_label or _get_metric_source_label(source),
            "riskSource": risk_source,
            "riskSourceLabel": risk_source_label,
            "isFallbackToInception": False,
        }

    start_date = pd.to_datetime(nav_dataframe.iloc[0]["date"], errors="coerce")
    end_date = pd.to_datetime(nav_dataframe.iloc[-1]["date"], errors="coerce")
    fallback_to_inception = False
    if pd.notna(start_date) and pd.notna(end_date):
        fallback_to_inception = (end_date - start_date).days < (_METRIC_WINDOW_DAYS - 30)

    label = "成立以来" if fallback_to_inception else "近一年"
    return {
        "type": "since_inception" if fallback_to_inception else "one_year",
        "label": label,
        "startDate": "" if pd.isna(start_date) else start_date.strftime("%Y-%m-%d"),
        "endDate": "" if pd.isna(end_date) else end_date.strftime("%Y-%m-%d"),
        "tradingDays": int(len(nav_dataframe)),
        "source": source,
        "sourceLabel": source_label or _get_metric_source_label(source),
        "riskSource": risk_source,
        "riskSourceLabel": risk_source_label,
        "isFallbackToInception": fallback_to_inception,
    }


def _get_metric_source_label(source: str) -> str:
    """返回指标数据源口径说明。"""
    if source == "daily_return_cumprod":
        return "日收益率复利累乘虚拟复权净值口径"
    if source == "cumulative_return":
        return "累计收益率/平台阶段涨幅口径"
    if source == "accumulated_nav":
        return "累计净值序列标准收益率口径"
    return "单位净值展示口径"


def _get_daily_return_series(nav_dataframe: pd.DataFrame) -> pd.Series:
    """提取已转为小数的日收益率序列，作为收益与风险指标唯一计算基础。"""
    if nav_dataframe.empty or "daily_return" not in nav_dataframe.columns:
        return pd.Series(dtype="float64")

    daily_return = pd.to_numeric(nav_dataframe["daily_return"], errors="coerce").dropna()
    daily_return = daily_return[daily_return > -1]
    return daily_return.reset_index(drop=True)


def _build_proxy_adjusted_nav_series(nav_dataframe: pd.DataFrame) -> pd.Series:
    """基于日收益率复利累乘构建虚拟复权净值曲线。"""
    daily_return = _get_daily_return_series(nav_dataframe)
    if daily_return.empty:
        return pd.Series(dtype="float64")

    proxy_adj_nav = (1 + daily_return).cumprod()
    proxy_adj_nav = proxy_adj_nav.replace([np.inf, -np.inf], np.nan).dropna()
    return proxy_adj_nav.reset_index(drop=True)


def _calc_period_return(nav_dataframe: pd.DataFrame) -> float:
    """基于日收益率 cumprod 虚拟复权净值计算窗口收益率。"""
    proxy_adj_nav = _build_proxy_adjusted_nav_series(nav_dataframe)
    if proxy_adj_nav.empty:
        return 0.0

    period_return = float(proxy_adj_nav.iloc[-1]) - 1
    return period_return if np.isfinite(period_return) else 0.0


def _format_metric_trace_point(nav_dataframe: pd.DataFrame, point_index: int) -> str:
    """格式化指标窗口端点，用于严重口径问题排查。"""
    if nav_dataframe.empty:
        return "无可用数据"

    required_columns = {"date", "daily_return"}
    if not required_columns.issubset(set(nav_dataframe.columns)):
        return "无可用数据"

    sorted_dataframe = nav_dataframe.copy()
    sorted_dataframe["date"] = pd.to_datetime(sorted_dataframe["date"], errors="coerce")
    sorted_dataframe["daily_return"] = pd.to_numeric(sorted_dataframe["daily_return"], errors="coerce")
    sorted_dataframe = sorted_dataframe.dropna(subset=["date", "daily_return"])
    sorted_dataframe = sorted_dataframe.sort_values(by="date").reset_index(drop=True)
    if sorted_dataframe.empty:
        return "无可用数据"

    row = sorted_dataframe.iloc[point_index]
    return f"{row['date'].strftime('%Y-%m-%d')} / 日收益率 {float(row['daily_return']):.6f}"


def _safe_round(value: Any, digits: int) -> float:
    """安全四舍五入，避免 NaN/Infinity 进入 JSON 响应。"""
    numeric_value = pd.to_numeric(value, errors="coerce")
    if pd.isna(numeric_value) or not np.isfinite(float(numeric_value)):
        return 0.0
    return round(float(numeric_value), digits)


def _calc_sharpe_ratio(nav_dataframe: pd.DataFrame) -> float:
    """基于小数日收益率序列计算年化夏普比率。"""
    daily_return = _get_daily_return_series(nav_dataframe)
    if daily_return.empty:
        return 0.0

    std_value = float(daily_return.std())
    if std_value == 0 or not np.isfinite(std_value):
        return 0.0

    risk_free_daily = 0.02 / 252
    sharpe_ratio = ((float(daily_return.mean()) - risk_free_daily) / std_value) * np.sqrt(252)
    return float(sharpe_ratio) if np.isfinite(sharpe_ratio) else 0.0


def _calc_annualized_volatility(nav_dataframe: pd.DataFrame) -> float:
    """基于小数日收益率序列计算年化波动率。"""
    daily_return = _get_daily_return_series(nav_dataframe)
    if daily_return.empty:
        return 0.0

    daily_volatility = float(daily_return.std())
    if daily_volatility == 0 or not np.isfinite(daily_volatility):
        return 0.0

    annualized_volatility = daily_volatility * np.sqrt(252)
    return float(annualized_volatility) if np.isfinite(annualized_volatility) else 0.0


def _calc_max_drawdown(nav_dataframe: pd.DataFrame) -> float:
    """基于日收益率 cumprod 虚拟复权净值计算最大回撤。"""
    proxy_adj_nav = _build_proxy_adjusted_nav_series(nav_dataframe)
    if proxy_adj_nav.empty:
        return 0.0

    rolling_peak = proxy_adj_nav.cummax()
    drawdown = proxy_adj_nav / rolling_peak - 1
    max_drawdown = drawdown.min()
    return float(max_drawdown) if np.isfinite(max_drawdown) else 0.0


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

    if stock_code_column is not None and stock_code_column in normalized.columns:
        normalized = normalized.drop_duplicates(subset=[stock_code_column], keep="first")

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


def _normalize_stock_lookup_key(raw_value: Any) -> str:
    """标准化股票代码/名称，用于行业映射查询。"""
    return str(raw_value or "").strip().upper()


def _resolve_mock_industry(stock_name: str, stock_code: str | None) -> str:
    """使用硬编码行业映射为重仓股回填行业。"""
    lookup_candidates = []
    if stock_code:
        lookup_candidates.append(_normalize_stock_lookup_key(stock_code))
    lookup_candidates.append(_normalize_stock_lookup_key(stock_name))

    for candidate in lookup_candidates:
        if not candidate:
            continue
        matched_industry = MOCK_INDUSTRY_MAP.get(candidate)
        if matched_industry:
            return matched_industry

    return "其他行业"


def _build_fund_industry_payload_from_positions(
    positions: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """基于前十大重仓股反查行业并聚合行业占比。"""
    if not positions:
        return []

    grouped: dict[str, float] = {}
    for item in positions:
        stock_name = str(item.get("stockName", "")).strip()
        stock_code = str(item.get("stockCode", "")).strip() or None
        position_ratio = float(item.get("positionRatio", 0.0))

        if not stock_name or position_ratio <= 0:
            continue

        industry_name = _resolve_mock_industry(stock_name=stock_name, stock_code=stock_code)
        grouped[industry_name] = grouped.get(industry_name, 0.0) + position_ratio

    if not grouped:
        return []

    industry_payload = [
        {"name": industry_name, "value": round(ratio, 4)}
        for industry_name, ratio in grouped.items()
    ]
    industry_payload.sort(key=lambda item: item["value"], reverse=True)
    return industry_payload


def _load_fund_holding_distribution(fund_code: str) -> Dict[str, Any]:
    current_year = datetime.now().year
    candidate_years = [current_year, current_year - 1, current_year - 2]

    holding_dataframe: pd.DataFrame | None = None
    for year in candidate_years:
        try:
            dataframe = ak.fund_portfolio_hold_em(symbol=fund_code, date=year)
        except Exception:
            continue

        if dataframe is None or dataframe.empty:
            continue

        holding_dataframe = dataframe
        break

    if holding_dataframe is None or holding_dataframe.empty:
        return {
            "positions": [],
            "industryDistribution": [],
            "message": _NO_HOLDING_PUBLIC_DATA_MESSAGE,
            "quarterLabel": "",
        }

    holding_dataframe, quarter_label = _extract_latest_quarter_holding_dataframe(holding_dataframe)

    stock_name_column = _pick_first_existing_column(holding_dataframe, ["股票名称", "证券名称", "持仓名称"])
    stock_ratio_column = _pick_first_existing_column(holding_dataframe, ["占净值比例", "持仓占比", "持股占比"])
    stock_code_column = _pick_first_existing_column(holding_dataframe, ["股票代码", "证券代码", "持仓代码"])

    if stock_name_column is None or stock_ratio_column is None:
        return {
            "positions": [],
            "industryDistribution": [],
            "message": _NO_HOLDING_PUBLIC_DATA_MESSAGE,
            "quarterLabel": "",
        }

    positions = _build_fund_position_payload(
        holding_dataframe=holding_dataframe,
        stock_name_column=stock_name_column,
        stock_ratio_column=stock_ratio_column,
        stock_code_column=stock_code_column,
    )

    industry_distribution = _build_fund_industry_payload_from_positions(positions)

    message = ""
    if not positions:
        message = _NO_HOLDING_PUBLIC_DATA_MESSAGE

    return {
        "positions": positions,
        "industryDistribution": industry_distribution,
        "message": message,
        "quarterLabel": quarter_label,
    }


def _build_default_fund_data(fund_code: str, message: str = "") -> Dict[str, Any]:
    """构建基金详情默认空结构，确保接口在异常场景下稳定返回。"""
    normalized_code = fund_code.strip()
    return {
        "cacheSchemaVersion": _FUND_DETAIL_CACHE_SCHEMA_VERSION,
        "code": normalized_code,
        "name": f"基金{normalized_code}" if normalized_code else "基金",
        "nav": 0.0,
        "dailyGrowthRate": 0.0,
        "oneYearReturn": 0.0,
        "annualizedVolatility": 0.0,
        "sharpeRatio": 0.0,
        "maxDrawdown": 0.0,
        "metricWindow": {
            "type": "one_year",
            "label": "近一年",
            "startDate": "",
            "endDate": "",
            "tradingDays": 0,
            "source": "daily_return_cumprod",
            "sourceLabel": "日收益率复利累乘虚拟复权净值口径",
            "riskSource": "daily_return_cumprod",
            "riskSourceLabel": "日收益率复利累乘虚拟复权净值风险口径",
            "isFallbackToInception": False,
        },
        "chartWindow": {
            "type": "six_months",
            "label": "近6月",
            "startDate": "",
            "endDate": "",
            "tradingDays": 0,
            "source": "daily_return_cumprod",
            "sourceLabel": "日收益率复利累乘虚拟复权净值口径",
            "riskSource": "daily_return_cumprod",
            "riskSourceLabel": "日收益率复利累乘虚拟复权净值风险口径",
            "isFallbackToInception": False,
        },
        "chartReturn": 0.0,
        "chartMaxDrawdown": 0.0,
        "history": {"dates": [], "values": []},
        "aiAnalysis": "",
        "fundHolding": {
            "positions": [],
            "industryDistribution": [],
            "message": message or _NO_HOLDING_PUBLIC_DATA_MESSAGE,
            "quarterLabel": "",
        },
    }


def get_fund_base_info(
    fund_code: str,
    include_ai_analysis: bool = True,
    force_refresh: bool = False,
) -> Dict[str, Any]:
    """根据基金代码获取基础信息，字段命名严格对齐前端 FundBaseInfo。"""
    normalized_code = fund_code.strip()
    if not normalized_code:
        raise BusinessError("基金代码不能为空")

    should_use_file_cache = _should_enable_fund_detail_file_cache()
    cache_status = "disabled"
    if should_use_file_cache:
        cache_file_path = _resolve_fund_detail_cache_path(normalized_code)
        if force_refresh:
            cache_status = "force_refresh"
        elif os.path.exists(cache_file_path):
            try:
                modified_at = os.path.getmtime(cache_file_path)
                cache_age_seconds = time.time() - modified_at
                cache_status = "hit" if cache_age_seconds < _CACHE_TTL_SECONDS else "expired"
            except Exception:
                cache_status = "miss"
        else:
            cache_status = "miss"

    if should_use_file_cache and not force_refresh:
        cached_fund_data = _load_fund_detail_from_file_cache(normalized_code)
        if cached_fund_data is not None:
            return cached_fund_data

    default_fund_data = _build_default_fund_data(
        fund_code=normalized_code,
        message="持仓数据暂不可用，已返回默认结构",
    )

    try:
        nav_dataframe = _load_fund_nav_dataframe(normalized_code)
    except BusinessError as exc:
        logger.warning("基金净值为空，返回默认空结构 code=%s, error=%s", normalized_code, str(exc))
        return default_fund_data
    except Exception as exc:
        logger.warning("基金净值抓取失败，返回默认空结构 code=%s, error=%s", normalized_code, str(exc))
        return default_fund_data

    try:
        latest_row = nav_dataframe.iloc[-1]
        latest_nav = float(latest_row["nav"])

        latest_daily_growth = latest_row["daily_growth_rate"]
        if pd.isna(latest_daily_growth):
            nav_change = nav_dataframe["nav"].pct_change().iloc[-1]
            latest_daily_growth = 0.0 if pd.isna(nav_change) else float(nav_change)
        else:
            latest_daily_growth = float(latest_daily_growth) / 100

        metric_nav_dataframe = _filter_nav_dataframe_by_days(nav_dataframe, _METRIC_WINDOW_DAYS)
        metric_window = _build_metric_window_payload(
            metric_nav_dataframe,
            source="daily_return_cumprod",
            source_label="日收益率复利累乘虚拟复权净值口径",
            risk_source="daily_return_cumprod",
            risk_source_label="日收益率复利累乘虚拟复权净值风险口径",
        )
        one_year_return = _calc_period_return(metric_nav_dataframe)
        print(
            f"【Debug-计算溯源】近1年期初日期与日收益率: "
            f"{_format_metric_trace_point(metric_nav_dataframe, 0)}, "
            f"期末日期与日收益率: "
            f"{_format_metric_trace_point(metric_nav_dataframe, -1)}, "
            f"最终计算收益率: {one_year_return}"
        )
        annualized_volatility = _calc_annualized_volatility(metric_nav_dataframe)
        sharpe_ratio = _calc_sharpe_ratio(metric_nav_dataframe)
        max_drawdown = _calc_max_drawdown(metric_nav_dataframe)

        chart_nav_dataframe = _filter_nav_dataframe_by_months(nav_dataframe, _FUND_HISTORY_MONTHS)
        chart_window = _build_metric_window_payload(
            chart_nav_dataframe,
            source="daily_return_cumprod",
            source_label="日收益率复利累乘虚拟复权净值口径",
            risk_source="daily_return_cumprod",
            risk_source_label="日收益率复利累乘虚拟复权净值风险口径",
        )
        chart_window["type"] = "six_months"
        chart_window["label"] = "近6月"
        chart_window["isFallbackToInception"] = False
        chart_return = _calc_period_return(chart_nav_dataframe)
        chart_max_drawdown = _calc_max_drawdown(chart_nav_dataframe)
    except Exception as exc:
        logger.warning("基金量化指标计算失败，返回默认空结构 code=%s, error=%s", normalized_code, str(exc))
        return default_fund_data

    try:
        resolved_name = _get_fund_name(normalized_code)
    except Exception as exc:
        logger.warning("基金名称查询失败，使用兜底名称 code=%s, error=%s", normalized_code, str(exc))
        resolved_name = None

    history: Dict[str, list[Any]] = {"dates": [], "values": []}
    try:
        built_history = _build_history_payload(nav_dataframe)
        if built_history is not None:
            history = built_history
    except Exception as exc:
        logger.warning("基金历史序列构建失败，返回空序列 code=%s, error=%s", normalized_code, str(exc))

    ai_analysis = ""
    if include_ai_analysis:
        try:
            ai_analysis = generate_fund_diagnosis(
                {
                    "code": normalized_code,
                    "name": resolved_name or f"基金{normalized_code}",
                    "nav": _safe_round(latest_nav, 4),
                    "dailyGrowthRate": _safe_round(latest_daily_growth, 6),
                    "oneYearReturn": _safe_round(one_year_return, 6),
                    "annualizedVolatility": _safe_round(annualized_volatility, 6),
                    "sharpeRatio": _safe_round(sharpe_ratio, 4),
                    "maxDrawdown": _safe_round(max_drawdown, 6),
                    "metricWindow": metric_window,
                }
            )
        except Exception as exc:
            logger.warning("基金 AI 诊断生成失败，返回空分析 code=%s, error=%s", normalized_code, str(exc))
            ai_analysis = ""

    try:
        fund_holding = _load_fund_holding_distribution(normalized_code)
    except Exception as exc:
        logger.warning("基金持仓抓取失败，返回默认持仓结构 code=%s, error=%s", normalized_code, str(exc))
        fund_holding = default_fund_data["fundHolding"]

    fund_data = {
        "cacheSchemaVersion": _FUND_DETAIL_CACHE_SCHEMA_VERSION,
        "code": normalized_code,
        "name": resolved_name or f"基金{normalized_code}",
        "nav": _safe_round(latest_nav, 4),
        "dailyGrowthRate": _safe_round(latest_daily_growth, 6),
        "oneYearReturn": _safe_round(one_year_return, 6),
        "annualizedVolatility": _safe_round(annualized_volatility, 6),
        "sharpeRatio": _safe_round(sharpe_ratio, 4),
        "maxDrawdown": _safe_round(max_drawdown, 6),
        "metricWindow": metric_window,
        "chartWindow": chart_window,
        "chartReturn": _safe_round(chart_return, 6),
        "chartMaxDrawdown": _safe_round(chart_max_drawdown, 6),
        "history": history,
        "aiAnalysis": ai_analysis,
        "fundHolding": fund_holding,
    }

    if should_use_file_cache:
        _save_fund_detail_to_file_cache(normalized_code, fund_data)
        if cache_status in {"miss", "expired", "force_refresh"}:
            print(f"[Cache Expired/Miss] 已获取最新数据并更新缓存: {normalized_code}")

    return fund_data
