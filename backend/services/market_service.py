# -*- coding: utf-8 -*-
"""市场看板服务。"""
from __future__ import annotations

import copy
import json
import logging
import os
import threading
import time
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FutureTimeoutError
from typing import Any, Callable

import akshare as ak
import pandas as pd

from services.llm_service import is_llm_client_ready, run_llm_json_completion
from utils.performance_logger import log_cache_performance

_REQUIRED_INDEX_NAMES = ("上证指数", "深证成指", "创业板指", "沪深300")
_API_TIMEOUT = 12
_MEMORY_TTL = 60
_FILE_TTL = 300
_SUMMARY_MEMORY_TTL = 900
_SUMMARY_FILE_TTL = 1800
_CACHE_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "cache", "market_data")
os.makedirs(_CACHE_DIR, exist_ok=True)

_OVERVIEW_DATA: list[dict[str, Any]] | None = None
_OVERVIEW_AT = 0.0
_TEMP_DATA: dict[str, Any] | None = None
_TEMP_AT = 0.0
_TEMP_SUMMARY_DATA: dict[str, Any] | None = None
_TEMP_SUMMARY_AT = 0.0
_FLOW_DATA: list[dict[str, Any]] | None = None
_FLOW_AT = 0.0
_HOT_CONCEPT_DATA: list[dict[str, Any]] | None = None
_HOT_CONCEPT_AT = 0.0
_ANALYSIS_DATA: dict[str, Any] | None = None
_ANALYSIS_AT = 0.0
_TREND_DATA: list[dict[str, Any]] | None = None
_TREND_AT = 0.0
_WARMUP_STARTED = False
_WARMUP_LOCK = threading.Lock()

_FALLBACK_MARKET_OVERVIEW = [
    {
        "name": "上证指数",
        "latest": 3026.18,
        "change": 12.46,
        "changeRate": 0.41,
        "amount": 4268.35,
        "open": 3014.22,
        "prevClose": 3013.72,
        "high": 3031.56,
        "low": 3006.43,
    },
    {
        "name": "深证成指",
        "latest": 9618.35,
        "change": -24.12,
        "changeRate": -0.25,
        "amount": 5982.14,
        "open": 9648.12,
        "prevClose": 9642.47,
        "high": 9671.38,
        "low": 9588.21,
    },
    {
        "name": "创业板指",
        "latest": 1892.74,
        "change": 6.87,
        "changeRate": 0.36,
        "amount": 2136.48,
        "open": 1888.52,
        "prevClose": 1885.87,
        "high": 1898.16,
        "low": 1879.43,
    },
    {
        "name": "沪深300",
        "latest": 3548.26,
        "change": -4.33,
        "changeRate": -0.12,
        "amount": 4895.77,
        "open": 3554.91,
        "prevClose": 3552.59,
        "high": 3563.08,
        "low": 3539.74,
    },
]
_FALLBACK_MARKET_TEMPERATURE = {"advanceCount": 2318, "declineCount": 1796, "flatCount": 386, "advanceDeclineRatio": 1.29}
_FALLBACK_TEMPERATURE_SUMMARY = {
    "summary": "今日多空博弈激烈，市场主线处于混沌期，建议保持战略定力，耐心等待右侧确认信号。",
    "summaryGeneratedAt": "缓存/获取失败",
}
_FALLBACK_SECTOR_FLOWS = [
    {"name": "半导体与芯片设计", "netInflow": 12000000000.0, "direction": "in", "intensity": "strong"},
    {"name": "医药生物与创新药", "netInflow": 9800000000.0, "direction": "in", "intensity": "strong"},
    {"name": "算力基础设施", "netInflow": 7600000000.0, "direction": "in", "intensity": "medium"},
    {"name": "机器人与高端制造", "netInflow": 5600000000.0, "direction": "in", "intensity": "medium"},
    {"name": "高股息红利（电力/公用事业）", "netInflow": 3200000000.0, "direction": "in", "intensity": "weak"},
    {"name": "券商与资本市场", "netInflow": -4500000000.0, "direction": "out", "intensity": "strong"},
    {"name": "可选消费（家电/汽车）", "netInflow": -5200000000.0, "direction": "out", "intensity": "strong"},
    {"name": "地产链", "netInflow": -3900000000.0, "direction": "out", "intensity": "medium"},
    {"name": "白酒与食品饮料", "netInflow": -2800000000.0, "direction": "out", "intensity": "medium"},
    {"name": "港口航运", "netInflow": -1900000000.0, "direction": "out", "intensity": "weak"},
]
_FALLBACK_HOT_CONCEPTS = [
    {"name": "算力租赁", "changeRate": 6.82},
    {"name": "AI 手机", "changeRate": 5.96},
    {"name": "铜缆高速连接", "changeRate": 5.24},
    {"name": "创新药", "changeRate": 4.61},
    {"name": "机器人执行器", "changeRate": 3.92},
    {"name": "低空经济", "changeRate": 3.48},
]
_FALLBACK_INDEX_TREND = [
    {"date": "03-18", "shClose": 3050.23, "hs300Close": 3588.14}, {"date": "03-19", "shClose": 3062.87, "hs300Close": 3601.73},
    {"date": "03-20", "shClose": 3048.55, "hs300Close": 3583.02}, {"date": "03-21", "shClose": 3071.66, "hs300Close": 3612.24},
    {"date": "03-24", "shClose": 3086.94, "hs300Close": 3630.16}, {"date": "03-25", "shClose": 3094.18, "hs300Close": 3641.52},
    {"date": "03-26", "shClose": 3078.42, "hs300Close": 3626.37}, {"date": "03-27", "shClose": 3101.73, "hs300Close": 3654.91},
    {"date": "03-28", "shClose": 3112.06, "hs300Close": 3668.45}, {"date": "03-31", "shClose": 3099.28, "hs300Close": 3652.77},
    {"date": "04-01", "shClose": 3120.94, "hs300Close": 3679.22}, {"date": "04-02", "shClose": 3133.71, "hs300Close": 3694.88},
    {"date": "04-03", "shClose": 3118.55, "hs300Close": 3675.33}, {"date": "04-04", "shClose": 3142.86, "hs300Close": 3701.49},
    {"date": "04-07", "shClose": 3156.12, "hs300Close": 3719.67},
]


def _clone(payload: Any) -> Any:
    return copy.deepcopy(payload)


def _cache_file_path(key: str) -> str:
    return os.path.join(_CACHE_DIR, f"{key}.json")


def _read_file_cache(key: str, file_ttl: int) -> Any | None:
    cache_file = _cache_file_path(key)
    if not os.path.exists(cache_file):
        return None
    try:
        modified_at = os.path.getmtime(cache_file)
    except OSError:
        return None
    if (time.time() - modified_at) > file_ttl:
        return None
    try:
        with open(cache_file, "r", encoding="utf-8") as cache_handle:
            payload = json.load(cache_handle)
    except Exception as exc:
        logging.warning("读取市场文件缓存失败 %s: %s", key, str(exc))
        return None
    logging.info("[Market Cache Hit] file=%s", key)
    return payload


def _write_file_cache(key: str, payload: Any) -> None:
    cache_file = _cache_file_path(key)
    try:
        with open(cache_file, "w", encoding="utf-8") as cache_handle:
            json.dump(payload, cache_handle, ensure_ascii=False, indent=2)
    except Exception as exc:
        logging.warning("写入市场文件缓存失败 %s: %s", key, str(exc))


def _run_with_timeout(task: Callable[[], Any]) -> Any:
    with ThreadPoolExecutor(max_workers=1) as executor:
        future = executor.submit(task)
        try:
            return future.result(timeout=_API_TIMEOUT)
        except FutureTimeoutError as exc:
            logging.warning("检测到外部 API 响应缓慢，正在切换兜底数据")
            raise TimeoutError("外部数据源超时") from exc


def _set_overview(payload: list[dict[str, Any]]) -> None:
    global _OVERVIEW_DATA, _OVERVIEW_AT
    _OVERVIEW_DATA = _clone(payload)
    _OVERVIEW_AT = time.time()


def _set_temp(payload: dict[str, Any]) -> None:
    global _TEMP_DATA, _TEMP_AT
    _TEMP_DATA = _clone(payload)
    _TEMP_AT = time.time()


def _set_temp_summary(payload: dict[str, Any]) -> None:
    global _TEMP_SUMMARY_DATA, _TEMP_SUMMARY_AT
    _TEMP_SUMMARY_DATA = _clone(payload)
    _TEMP_SUMMARY_AT = time.time()


def _set_flow(payload: list[dict[str, Any]]) -> None:
    global _FLOW_DATA, _FLOW_AT
    _FLOW_DATA = _clone(payload)
    _FLOW_AT = time.time()


def _set_hot_concepts(payload: list[dict[str, Any]]) -> None:
    global _HOT_CONCEPT_DATA, _HOT_CONCEPT_AT
    _HOT_CONCEPT_DATA = _clone(payload)
    _HOT_CONCEPT_AT = time.time()


def _set_analysis(payload: dict[str, Any]) -> None:
    global _ANALYSIS_DATA, _ANALYSIS_AT
    _ANALYSIS_DATA = _clone(payload)
    _ANALYSIS_AT = time.time()


def _set_trend(payload: list[dict[str, Any]]) -> None:
    global _TREND_DATA, _TREND_AT
    _TREND_DATA = _clone(payload)
    _TREND_AT = time.time()


def _get_payload(
    *,
    key: str,
    memory_data: Any,
    updated_at: float,
    clone_func: Callable[[Any], Any],
    set_func: Callable[[Any], None],
    fetch_func: Callable[[], Any],
    fallback: Any | Callable[[], Any],
    memory_ttl: int = _MEMORY_TTL,
    file_ttl: int = _FILE_TTL,
) -> Any:
    now = time.time()
    if memory_data is not None and (now - updated_at) <= memory_ttl:
        logging.info("[Market Cache Hit] memory=%s", key)
        log_cache_performance(endpoint=key, status="HIT_MEMORY")
        return clone_func(memory_data)
    file_payload = _read_file_cache(key, file_ttl)
    if file_payload is not None:
        set_func(file_payload)
        log_cache_performance(endpoint=key, status="HIT_FILE")
        return clone_func(file_payload)
    logging.info("[Market Cache Miss] %s", key)
    log_cache_performance(endpoint=key, status="MISS_FETCH")
    try:
        payload = fetch_func()
    except Exception as exc:
        logging.warning("市场数据抓取失败，改用兜底数据 %s: %s", key, str(exc))
        payload = fallback() if callable(fallback) else _clone(fallback)
    set_func(payload)
    _write_file_cache(key, payload)
    return clone_func(payload)


def _normalize_number(value: Any, default: float = 0.0) -> float:
    try:
        text = str(value).replace(",", "").replace("%", "").strip()
        if text == "" or text.lower() == "nan":
            return default
        return float(text)
    except Exception:
        return default


def _pick_column(columns: list[str], candidates: tuple[str, ...]) -> str | None:
    normalized_lookup = {str(column).replace(" ", "").strip().lower(): str(column) for column in columns}
    for candidate in candidates:
        normalized_candidate = candidate.replace(" ", "").strip().lower()
        if normalized_candidate in normalized_lookup:
            return normalized_lookup[normalized_candidate]
    return None


def _build_index_snapshot(row: pd.Series, field_map: dict[str, str | None]) -> dict[str, Any]:
    latest = round(_normalize_number(row.get(field_map["latest"])), 2)
    prev_close = round(_normalize_number(row.get(field_map["prev_close"]), latest), 2)
    change = round(_normalize_number(row.get(field_map["change"]), latest - prev_close), 2)
    open_price = round(_normalize_number(row.get(field_map["open"]), prev_close), 2)
    high = round(_normalize_number(row.get(field_map["high"]), max(latest, open_price, prev_close)), 2)
    low = round(_normalize_number(row.get(field_map["low"]), min(latest, open_price, prev_close)), 2)
    amount = round(_normalize_number(row.get(field_map["amount"])) / 1e8, 2) if field_map["amount"] else 0.0
    return {
        "latest": latest,
        "change": change,
        "changeRate": round(_normalize_number(row.get(field_map["change_rate"])), 2),
        "amount": amount,
        "open": open_price,
        "prevClose": prev_close,
        "high": max(high, latest, open_price, prev_close),
        "low": min(low, latest, open_price, prev_close),
    }


def _fetch_market_overview() -> list[dict[str, Any]]:
    def task() -> list[dict[str, Any]]:
        dataframe = ak.stock_zh_index_spot_sina()
        if dataframe is None or dataframe.empty:
            raise ValueError("市场概览数据为空")
        columns = [str(column) for column in dataframe.columns]
        name_column = _pick_column(columns, ("名称", "name"))
        field_map = {
            "latest": _pick_column(columns, ("最新价", "最新", "close", "最新点位")),
            "change": _pick_column(columns, ("涨跌额", "涨跌", "change")),
            "change_rate": _pick_column(columns, ("涨跌幅", "changepercent", "change_rate")),
            "amount": _pick_column(columns, ("成交额", "amount", "成交金额")),
            "open": _pick_column(columns, ("今开", "开盘", "open")),
            "prev_close": _pick_column(columns, ("昨收", "昨收盘", "前收盘", "settlement", "prevclose")),
            "high": _pick_column(columns, ("最高", "最高价", "high")),
            "low": _pick_column(columns, ("最低", "最低价", "low")),
        }
        if name_column is None or not all([field_map["latest"], field_map["change"], field_map["change_rate"]]):
            raise ValueError("市场概览字段缺失")
        payload: list[dict[str, Any]] = []
        for index_name in _REQUIRED_INDEX_NAMES:
            matched = dataframe[dataframe[name_column].astype(str).str.strip() == index_name]
            if matched.empty:
                continue
            row = matched.iloc[0]
            snapshot = _build_index_snapshot(row, field_map)
            payload.append({"name": index_name, **snapshot})
        if len(payload) != len(_REQUIRED_INDEX_NAMES):
            raise ValueError("市场概览关键指数不完整")
        return payload
    return _run_with_timeout(task)


def _fetch_temp() -> dict[str, Any]:
    def task() -> dict[str, Any]:
        dataframe = ak.stock_zh_a_spot_em()
        if dataframe is None or dataframe.empty:
            raise ValueError("市场温度数据为空")
        change_rate_column = next((col for col in ["涨跌幅", "涨跌幅%", "changepercent"] if col in dataframe.columns), None)
        if change_rate_column is None:
            raise ValueError("市场温度字段缺失")
        change_rate_series = pd.to_numeric(dataframe[change_rate_column], errors="coerce").fillna(0)
        advance_count = int((change_rate_series > 0).sum())
        decline_count = int((change_rate_series < 0).sum())
        flat_count = int((change_rate_series == 0).sum())
        ratio = round(advance_count / decline_count, 2) if decline_count > 0 else float(advance_count)
        return {"advanceCount": advance_count, "declineCount": decline_count, "flatCount": flat_count, "advanceDeclineRatio": ratio}
    return _run_with_timeout(task)


def _build_flow_intensity(rank_index: int) -> str:
    if rank_index <= 1:
        return "strong"
    if rank_index <= 3:
        return "medium"
    return "weak"


def _fetch_flows() -> list[dict[str, Any]]:
    def task() -> list[dict[str, Any]]:
        dataframe = ak.stock_sector_fund_flow_rank(indicator="今日")
        if dataframe is None or dataframe.empty:
            raise ValueError("行业资金流数据为空")
        name_column = next((col for col in ["名称", "行业", "name"] if col in dataframe.columns), None)
        net_inflow_column = next((col for col in ["今日主力净流入-净额", "今日主力净流入", "净流入", "net_inflow"] if col in dataframe.columns), None)
        if not all([name_column, net_inflow_column]):
            raise ValueError("行业资金流字段缺失")
        normalized = dataframe[[name_column, net_inflow_column]].copy()
        normalized[name_column] = normalized[name_column].astype(str).str.strip()
        normalized[net_inflow_column] = pd.to_numeric(normalized[net_inflow_column], errors="coerce")
        normalized = normalized.dropna(subset=[name_column, net_inflow_column])
        normalized = normalized[normalized[name_column] != ""]
        if normalized.empty:
            raise ValueError("行业资金流标准化后为空")
        top_in = normalized.sort_values(by=net_inflow_column, ascending=False).head(5).reset_index(drop=True)
        top_out = normalized.sort_values(by=net_inflow_column, ascending=True).head(5).reset_index(drop=True)
        payload: list[dict[str, Any]] = []
        for idx, (_, row) in enumerate(top_in.iterrows()):
            payload.append({"name": str(row[name_column]), "netInflow": float(row[net_inflow_column]), "direction": "in", "intensity": _build_flow_intensity(idx)})
        for idx, (_, row) in enumerate(top_out.iterrows()):
            payload.append({"name": str(row[name_column]), "netInflow": float(row[net_inflow_column]), "direction": "out", "intensity": _build_flow_intensity(idx)})
        return payload
    return _run_with_timeout(task)


def _fetch_hot_concepts() -> list[dict[str, Any]]:
    def task() -> list[dict[str, Any]]:
        dataframe = ak.stock_board_concept_name_em()
        if dataframe is None or dataframe.empty:
            raise ValueError("热门题材数据为空")
        name_column = next((col for col in ["板块名称", "名称", "name"] if col in dataframe.columns), None)
        change_rate_column = next((col for col in ["涨跌幅", "涨跌幅%", "changepercent"] if col in dataframe.columns), None)
        if not all([name_column, change_rate_column]):
            raise ValueError("热门题材字段缺失")
        normalized = dataframe[[name_column, change_rate_column]].copy()
        normalized[name_column] = normalized[name_column].astype(str).str.strip()
        normalized[change_rate_column] = pd.to_numeric(normalized[change_rate_column], errors="coerce")
        normalized = normalized.dropna(subset=[name_column, change_rate_column])
        normalized = normalized[normalized[name_column] != ""]
        normalized = normalized.sort_values(by=change_rate_column, ascending=False).head(6)
        if normalized.empty:
            raise ValueError("热门题材标准化后为空")
        return [{"name": str(row[name_column]), "changeRate": round(float(row[change_rate_column]), 2)} for _, row in normalized.iterrows()]
    return _run_with_timeout(task)


def _fetch_trend() -> list[dict[str, Any]]:
    def task() -> list[dict[str, Any]]:
        sh_df = ak.stock_zh_index_daily(symbol="sh000001")
        hs300_df = ak.stock_zh_index_daily(symbol="sh000300")
        if sh_df is None or sh_df.empty or hs300_df is None or hs300_df.empty:
            raise ValueError("指数趋势数据为空")
        sh_normalized = sh_df[["date", "close"]].copy().rename(columns={"close": "shClose"})
        hs300_normalized = hs300_df[["date", "close"]].copy().rename(columns={"close": "hs300Close"})
        sh_normalized["date"] = pd.to_datetime(sh_normalized["date"], errors="coerce")
        hs300_normalized["date"] = pd.to_datetime(hs300_normalized["date"], errors="coerce")
        merged = pd.merge(sh_normalized, hs300_normalized, on="date", how="inner")
        merged = merged.dropna(subset=["date", "shClose", "hs300Close"]).sort_values(by="date").tail(60)
        if merged.empty:
            raise ValueError("指数趋势合并后为空")
        return [{"date": row["date"].strftime("%m-%d"), "shClose": round(float(row["shClose"]), 2), "hs300Close": round(float(row["hs300Close"]), 2)} for _, row in merged.iterrows()]
    return _run_with_timeout(task)


def get_market_overview() -> list[dict[str, Any]]:
    return _get_payload(
        key="overview",
        memory_data=_OVERVIEW_DATA,
        updated_at=_OVERVIEW_AT,
        clone_func=_clone,
        set_func=_set_overview,
        fetch_func=_fetch_market_overview,
        fallback=_FALLBACK_MARKET_OVERVIEW,
    )


def _build_temperature_summary_fallback(temp_data: dict[str, Any], overview_data: list[dict[str, Any]], flow_data: list[dict[str, Any]], hot_concepts: list[dict[str, Any]]) -> dict[str, Any]:
    ratio = float(temp_data.get("advanceDeclineRatio", 1.0))
    advance = int(temp_data.get("advanceCount", 0))
    decline = int(temp_data.get("declineCount", 0))
    top_index = sorted(overview_data, key=lambda item: float(item.get("changeRate", 0.0)), reverse=True)[0] if overview_data else None
    dominant_index = str(top_index.get("name", "市场主导指数")) if top_index else "市场主导指数"
    strongest_concept = str(hot_concepts[0].get("name", "热点题材")) if hot_concepts else "热点题材"
    top_flow = next((item for item in flow_data if str(item.get("direction")) == "in"), None)
    flow_name = str(top_flow.get("name", "主线方向")) if top_flow else "主线方向"

    if ratio >= 1.5:
        tone = "短线情绪偏强，盘面扩散能力较好"
    elif ratio <= 0.8:
        tone = "短线情绪偏谨慎，个股分化仍然明显"
    else:
        tone = "市场情绪处于均衡偏暖区间，暂未进入全面亢奋阶段"

    summary = (
        f"今日两市上涨 {advance} 家、下跌 {decline} 家，涨跌比约 {ratio:.2f}:1，{tone}。"
        f"指数层面以 {dominant_index} 的强弱切换作为盘面锚点，资金更集中流向 {flow_name}，并与 {strongest_concept} 等活跃题材形成共振。"
        "节奏上更适合围绕放量主线做低吸与跟随，若后续量能承接不足，高位追价仍需提防情绪回落后的快速分化。"
    )
    return {"summary": summary, "summaryGeneratedAt": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())}


def _safe_temperature_summary_payload(raw_text: str) -> dict[str, Any] | None:
    try:
        payload = json.loads(raw_text)
    except json.JSONDecodeError:
        return None
    if not isinstance(payload, dict):
        return None

    summary = str(payload.get("summary", "")).strip()
    if not summary:
        return None

    return {
        "summary": summary,
        "summaryGeneratedAt": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime()),
    }


def _fetch_temperature_summary() -> dict[str, Any]:
    temp_data = _get_payload(
        key="temperature",
        memory_data=_TEMP_DATA,
        updated_at=_TEMP_AT,
        clone_func=_clone,
        set_func=_set_temp,
        fetch_func=_fetch_temp,
        fallback=_FALLBACK_MARKET_TEMPERATURE,
    )
    overview_data = get_market_overview()
    flow_data = get_sector_flows()
    hot_concepts = get_hot_concepts()
    fallback = _build_temperature_summary_fallback(temp_data, overview_data, flow_data, hot_concepts)
    if not is_llm_client_ready():
        return fallback

    overview_text = "\n".join(
        f"- {item.get('name', '未知指数')}：最新{float(item.get('latest', 0.0)):.2f}，涨跌幅{float(item.get('changeRate', 0.0)):+.2f}%"
        for item in overview_data
    )
    flow_text = "\n".join(
        f"- {item.get('name', '未知行业')}：{float(item.get('netInflow', 0.0)) / 1e8:+.2f}亿"
        for item in flow_data[:6]
    )
    concept_text = "、".join(
        str(item.get("name", "")).strip() for item in hot_concepts[:3] if str(item.get("name", "")).strip()
    ) or "暂无明确热点"
    system_prompt = (
        "你是一个资深的 A 股操盘手，擅长盘后复盘与仓位风控。请基于客观数据给出专业结论，禁止编造未提供的数据。"
        "必须只返回严格 JSON，不要 Markdown，不要额外解释。"
        "JSON 结构固定为：{\"summary\":\"...\"}。"
        "summary 必须满足：3-4 句话、总字数 80-120 字；必须指出当前主线板块；必须给出一句简短风险或仓位提示；语言专业、克制、具备金融术语。"
    )
    user_prompt = (
        "请根据以下市场数据完成今日复盘：先判断多空强弱，再识别资金与题材共振主线，最后给出风险或仓位建议。"
        f"\n\n【市场温度】\n- 上涨家数：{int(temp_data.get('advanceCount', 0))}\n"
        f"- 下跌家数：{int(temp_data.get('declineCount', 0))}\n"
        f"- 平盘家数：{int(temp_data.get('flatCount', 0))}\n"
        f"- 涨跌比：{float(temp_data.get('advanceDeclineRatio', 0.0)):.2f}:1"
        f"\n\n【核心指数】\n{overview_text}"
        f"\n\n【资金焦点】\n{flow_text}"
        f"\n\n【热门题材】\n- {concept_text}"
    )
    llm_text = run_llm_json_completion(
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        fallback_text=json.dumps(fallback, ensure_ascii=False),
    )
    return _safe_temperature_summary_payload(llm_text) or fallback


def get_market_temperature() -> dict[str, Any]:
    temperature_payload = _get_payload(
        key="temperature",
        memory_data=_TEMP_DATA,
        updated_at=_TEMP_AT,
        clone_func=_clone,
        set_func=_set_temp,
        fetch_func=_fetch_temp,
        fallback=_FALLBACK_MARKET_TEMPERATURE,
    )
    summary_payload = _get_payload(
        key="temperature-summary",
        memory_data=_TEMP_SUMMARY_DATA,
        updated_at=_TEMP_SUMMARY_AT,
        clone_func=_clone,
        set_func=_set_temp_summary,
        fetch_func=_fetch_temperature_summary,
        fallback=lambda: _build_temperature_summary_fallback(
            temperature_payload,
            get_market_overview(),
            get_sector_flows(),
            get_hot_concepts(),
        ),
        memory_ttl=_SUMMARY_MEMORY_TTL,
        file_ttl=_SUMMARY_FILE_TTL,
    )
    merged_payload = _clone(temperature_payload)
    merged_payload.update(summary_payload)
    return merged_payload


def get_sector_flows() -> list[dict[str, Any]]:
    return _get_payload(key="sector-flows", memory_data=_FLOW_DATA, updated_at=_FLOW_AT, clone_func=_clone, set_func=_set_flow, fetch_func=_fetch_flows, fallback=_FALLBACK_SECTOR_FLOWS)


def get_hot_concepts() -> list[dict[str, Any]]:
    return _get_payload(key="hot-concepts", memory_data=_HOT_CONCEPT_DATA, updated_at=_HOT_CONCEPT_AT, clone_func=_clone, set_func=_set_hot_concepts, fetch_func=_fetch_hot_concepts, fallback=_FALLBACK_HOT_CONCEPTS)


def _build_market_analysis_fallback(overview_data: list[dict[str, Any]], temp_data: dict[str, Any], flow_data: list[dict[str, Any]], hot_concepts: list[dict[str, Any]]) -> dict[str, Any]:
    dominant_index = "暂无主导指数线索"
    if overview_data:
        top_index = sorted(overview_data, key=lambda item: float(item.get("changeRate", 0.0)), reverse=True)[0]
        dominant_index = f"{top_index.get('name', '未知指数')}领涨，涨跌幅{float(top_index.get('changeRate', 0.0)):+.2f}%，是今日盘面的主要牵引指数。"
    ratio = float(temp_data.get("advanceDeclineRatio", 1.0))
    top_in = next((item for item in flow_data if str(item.get("direction")) == "in"), None)
    top_out = next((item for item in sorted(flow_data, key=lambda item: float(item.get("netInflow", 0.0))) if str(item.get("direction")) == "out"), None)
    concept_names = "、".join(str(item.get("name", "")).strip() for item in hot_concepts[:3] if str(item.get("name", "")).strip()) or "热点轮动"
    return {
        "dominantIndex": dominant_index,
        "sentiment": {"comment": f"当前涨跌比约 {ratio:.2f}:1，市场情绪处于{'偏强' if ratio >= 1 else '偏弱'}区间，仍需观察量能是否持续放大。"},
        "styleBias": f"资金更偏好{top_in.get('name', '强势方向') if top_in else '进攻型题材'}，并与{concept_names}形成共振，风格偏交易型进攻。",
        "riskHint": f"注意{top_out.get('name', '弱势板块') if top_out else '高位题材'}的持续失血与轮动加速，避免在情绪一致时追高。",
        "generatedAt": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime()),
    }


def _safe_analysis_payload(raw_text: str) -> dict[str, Any] | None:
    try:
        payload = json.loads(raw_text)
    except json.JSONDecodeError:
        return None
    if not isinstance(payload, dict):
        return None
    sentiment = payload.get("sentiment", {}) if isinstance(payload.get("sentiment"), dict) else {}
    dominant_index = str(payload.get("dominantIndex", "")).strip()
    sentiment_comment = str(sentiment.get("comment", "")).strip()
    style_bias = str(payload.get("styleBias", "")).strip()
    risk_hint = str(payload.get("riskHint", "")).strip()
    if not all([dominant_index, sentiment_comment, style_bias, risk_hint]):
        return None
    return {
        "dominantIndex": dominant_index,
        "sentiment": {"comment": sentiment_comment},
        "styleBias": style_bias,
        "riskHint": risk_hint,
        "generatedAt": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime()),
    }


def _fetch_market_analysis() -> dict[str, Any]:
    overview_data = get_market_overview()
    temp_data = _get_payload(
        key="temperature",
        memory_data=_TEMP_DATA,
        updated_at=_TEMP_AT,
        clone_func=_clone,
        set_func=_set_temp,
        fetch_func=_fetch_temp,
        fallback=_FALLBACK_MARKET_TEMPERATURE,
    )
    flow_data = get_sector_flows()
    hot_concepts = get_hot_concepts()
    fallback = _build_market_analysis_fallback(overview_data, temp_data, flow_data, hot_concepts)
    if not is_llm_client_ready():
        return fallback

    overview_text = "\n".join(
        f"- {item.get('name', '未知指数')}：最新{float(item.get('latest', 0.0)):.2f}，涨跌幅{float(item.get('changeRate', 0.0)):+.2f}%"
        for item in overview_data
    )
    flow_text = "\n".join(
        f"- {item.get('name', '未知行业')}：{float(item.get('netInflow', 0.0)) / 1e8:+.2f}亿，方向={item.get('direction', 'unknown')}"
        for item in flow_data
    )
    concept_text = "\n".join(
        f"- {item.get('name', '未知题材')}：{float(item.get('changeRate', 0.0)):+.2f}%"
        for item in hot_concepts
    )
    system_prompt = (
        "你是一个资深 A 股量化操盘手。请根据提供的核心指数、涨跌家数、行业资金流和热门题材数据，输出一段极具洞察力的市场复盘 JSON。要求口吻专业、深刻，严禁废话。"
        "必须只返回严格 JSON，不要 Markdown，不要代码块，不要解释文本。"
        "JSON 结构固定为：{\"dominantIndex\":\"...\",\"sentiment\":{\"comment\":\"...\"},\"styleBias\":\"...\",\"riskHint\":\"...\"}。"
    )
    user_prompt = (
        "请根据以下市场背景输出盘面解读：dominantIndex 讲主导指数与驱动，sentiment.comment 讲情绪与赚钱效应，styleBias 讲风格与主线，riskHint 讲风险。"
        f"\n\n【核心指数走势】\n{overview_text}"
        f"\n\n【市场温度】\n- 上涨家数：{int(temp_data.get('advanceCount', 0))}"
        f"\n- 下跌家数：{int(temp_data.get('declineCount', 0))}"
        f"\n- 平盘家数：{int(temp_data.get('flatCount', 0))}"
        f"\n- 涨跌比：{float(temp_data.get('advanceDeclineRatio', 0.0)):.2f}:1"
        f"\n\n【行业资金流 Top10】\n{flow_text}"
        f"\n\n【热门风口 Top6】\n{concept_text}"
    )
    llm_text = run_llm_json_completion(
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        fallback_text=json.dumps(fallback, ensure_ascii=False),
    )
    return _safe_analysis_payload(llm_text) or fallback


def get_market_analysis() -> dict[str, Any]:
    return _get_payload(
        key="analysis",
        memory_data=_ANALYSIS_DATA,
        updated_at=_ANALYSIS_AT,
        clone_func=_clone,
        set_func=_set_analysis,
        fetch_func=_fetch_market_analysis,
        fallback=lambda: _build_market_analysis_fallback(
            get_market_overview(),
            _get_payload(
                key="temperature",
                memory_data=_TEMP_DATA,
                updated_at=_TEMP_AT,
                clone_func=_clone,
                set_func=_set_temp,
                fetch_func=_fetch_temp,
                fallback=_FALLBACK_MARKET_TEMPERATURE,
            ),
            get_sector_flows(),
            get_hot_concepts(),
        ),
    )


def get_index_trend() -> list[dict[str, Any]]:
    return _get_payload(key="trend", memory_data=_TREND_DATA, updated_at=_TREND_AT, clone_func=_clone, set_func=_set_trend, fetch_func=_fetch_trend, fallback=_FALLBACK_INDEX_TREND)


def _warmup_market_cache_task() -> None:
    logging.info("开始后台静默预热市场缓存")
    for loader in [get_market_overview, get_market_temperature, get_index_trend, get_sector_flows, get_hot_concepts, get_market_analysis]:
        try:
            loader()
        except Exception as exc:
            logging.warning("后台静默预热单项失败: %s", str(exc))
    logging.info("后台静默预热市场缓存完成")


def start_market_cache_warmup() -> None:
    global _WARMUP_STARTED
    with _WARMUP_LOCK:
        if _WARMUP_STARTED:
            return
        _WARMUP_STARTED = True
    threading.Thread(target=_warmup_market_cache_task, name="market-cache-warmup", daemon=True).start()


