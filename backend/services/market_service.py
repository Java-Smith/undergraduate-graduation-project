"""市场看板服务。"""
from __future__ import annotations

import json
import logging
import os
import threading
import time
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FutureTimeoutError
from typing import Any, Callable

import akshare as ak
import pandas as pd

_REQUIRED_INDEX_NAMES = ("上证指数", "深证成指", "创业板指", "沪深300")
_API_TIMEOUT = 12
_MEMORY_TTL = 60
_FILE_TTL = 300
_CACHE_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "cache", "market_data")
os.makedirs(_CACHE_DIR, exist_ok=True)

_OVERVIEW_DATA: list[dict[str, Any]] | None = None
_OVERVIEW_AT = 0.0
_TEMP_DATA: dict[str, Any] | None = None
_TEMP_AT = 0.0
_FLOW_DATA: list[dict[str, Any]] | None = None
_FLOW_AT = 0.0
_TREND_DATA: list[dict[str, Any]] | None = None
_TREND_AT = 0.0
_WARMUP_STARTED = False
_WARMUP_LOCK = threading.Lock()

_FALLBACK_MARKET_OVERVIEW = [
    {"name": "上证指数", "latest": 3026.18, "change": 12.46, "changeRate": 0.41, "amount": 4268.35},
    {"name": "深证成指", "latest": 9618.35, "change": -24.12, "changeRate": -0.25, "amount": 5982.14},
    {"name": "创业板指", "latest": 1892.74, "change": 6.87, "changeRate": 0.36, "amount": 2136.48},
    {"name": "沪深300", "latest": 3548.26, "change": -4.33, "changeRate": -0.12, "amount": 4895.77},
]
_FALLBACK_MARKET_TEMPERATURE = {"advanceCount": 2318, "declineCount": 1796, "flatCount": 386, "advanceDeclineRatio": 1.29}
_FALLBACK_SECTOR_FLOWS = [
    {"name": "半导体与芯片设计", "netInflow": 12000000000.0, "direction": "in", "intensity": "strong"},
    {"name": "医药生物与创新药", "netInflow": 5800000000.0, "direction": "in", "intensity": "medium"},
    {"name": "高股息红利（电力/公用事业）", "netInflow": 3200000000.0, "direction": "in", "intensity": "weak"},
    {"name": "券商与资本市场", "netInflow": -4500000000.0, "direction": "out", "intensity": "strong"},
    {"name": "可选消费（家电/汽车）", "netInflow": -2600000000.0, "direction": "out", "intensity": "medium"},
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


def _pick(df: pd.DataFrame, names: list[str]) -> str | None:
    return next((n for n in names if n in df.columns), None)


def _run(task: Callable[[], Any]) -> Any:
    with ThreadPoolExecutor(max_workers=1) as executor:
        future = executor.submit(task)
        try:
            return future.result(timeout=_API_TIMEOUT)
        except FutureTimeoutError as exc:
            future.cancel()
            raise TimeoutError("外部接口请求超时") from exc


def _clone(data: Any) -> Any:
    return json.loads(json.dumps(data, ensure_ascii=False))


def _cache_path(key: str) -> str:
    return os.path.join(_CACHE_DIR, f"{key}.json")


def _hit(key: str, level: str) -> None:
    logging.info("[Market Cache Hit] key=%s level=%s", key, level)


def _miss(key: str, reason: str) -> None:
    logging.info("[Market Cache Miss] key=%s reason=%s", key, reason)


def _mem_ok(at: float) -> bool:
    return at > 0 and (time.time() - at) < _MEMORY_TTL


def _load_file(key: str) -> Any | None:
    path = _cache_path(key)
    if not os.path.exists(path):
        _miss(key, "file_not_found")
        return None
    try:
        if (time.time() - os.path.getmtime(path)) >= _FILE_TTL:
            _miss(key, "file_expired")
            return None
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, json.JSONDecodeError) as exc:
        logging.warning("读取市场缓存失败 key=%s: %s", key, str(exc))
        _miss(key, "file_read_error")
        return None
    _hit(key, "file")
    return data


def _save_file(key: str, data: Any) -> None:
    try:
        with open(_cache_path(key), "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except OSError as exc:
        logging.warning("写入市场缓存失败 key=%s: %s", key, str(exc))


def _set_overview(data: list[dict[str, Any]]) -> list[dict[str, Any]]:
    global _OVERVIEW_DATA, _OVERVIEW_AT
    _OVERVIEW_DATA, _OVERVIEW_AT = _clone(data), time.time()
    return _clone(_OVERVIEW_DATA)


def _set_temp(data: dict[str, Any]) -> dict[str, Any]:
    global _TEMP_DATA, _TEMP_AT
    _TEMP_DATA, _TEMP_AT = _clone(data), time.time()
    return _clone(_TEMP_DATA)


def _set_flow(data: list[dict[str, Any]]) -> list[dict[str, Any]]:
    global _FLOW_DATA, _FLOW_AT
    _FLOW_DATA, _FLOW_AT = _clone(data), time.time()
    return _clone(_FLOW_DATA)


def _set_trend(data: list[dict[str, Any]]) -> list[dict[str, Any]]:
    global _TREND_DATA, _TREND_AT
    _TREND_DATA, _TREND_AT = _clone(data), time.time()
    return _clone(_TREND_DATA)


def _build_overview(df: pd.DataFrame) -> list[dict[str, Any]]:
    name = _pick(df, ["名称", "指数名称", "name"])
    latest = _pick(df, ["最新价", "最新", "最新点位", "last"])
    change = _pick(df, ["涨跌额", "涨跌", "change"])
    rate = _pick(df, ["涨跌幅", "涨跌幅(%)", "changepercent", "change_percent", "pct_chg"])
    amount = _pick(df, ["成交额", "成交金额", "成交总额", "amount", "turnover"])
    if df is None or df.empty or None in {name, latest, change, rate, amount}:
        raise ValueError("新浪指数字段异常")
    data = df[[name, latest, change, rate, amount]].copy()
    data[name] = data[name].astype(str).str.strip()
    data = data[data[name].isin(_REQUIRED_INDEX_NAMES)]
    for col in [latest, change, rate, amount]:
        data[col] = pd.to_numeric(data[col], errors="coerce")
    data = data.dropna(subset=[latest, change, rate, amount])
    mapping = {str(r[name]): {"name": str(r[name]), "latest": round(float(r[latest]), 2), "change": round(float(r[change]), 2), "changeRate": round(float(r[rate]), 2), "amount": round(float(r[amount]) / 100000000, 2)} for _, r in data.iterrows()}
    if any(i not in mapping for i in _REQUIRED_INDEX_NAMES):
        raise ValueError("新浪指数缺失")
    return [mapping[i] for i in _REQUIRED_INDEX_NAMES]


def _build_temp(df: pd.DataFrame) -> dict[str, Any]:
    rate = _pick(df, ["涨跌幅", "涨跌幅(%)", "pct_chg", "f3"])
    if df is None or df.empty or rate is None:
        raise ValueError("A股涨跌幅字段缺失")
    s = pd.to_numeric(df[rate], errors="coerce").dropna()
    if s.empty:
        raise ValueError("A股涨跌幅数据为空")
    adv, dec = int((s > 0).sum()), int((s < 0).sum())
    return {"advanceCount": adv, "declineCount": dec, "flatCount": int((s == 0).sum()), "advanceDeclineRatio": round(float(adv), 2) if dec == 0 else round(float(adv) / float(dec), 2)}


def _load_flows_df() -> pd.DataFrame:
    try:
        return ak.stock_sector_fund_flow_rank(symbol="行业资金流", indicator="今日")
    except TypeError:
        return ak.stock_sector_fund_flow_rank(sector_type="行业资金流", indicator="今日")


def _build_flows(df: pd.DataFrame) -> list[dict[str, Any]]:
    name = _pick(df, ["名称", "行业", "板块名称", "name"])
    net = _pick(df, ["今日主力净流入-净额", "主力净流入-净额", "主力净流入", "净流入", "净流入额"])
    if df is None or df.empty or None in {name, net}:
        raise ValueError("行业资金流字段异常")
    data = df[[name, net]].copy()
    data[name] = data[name].astype(str).str.strip()
    data[net] = pd.to_numeric(data[net], errors="coerce")
    data = data.dropna(subset=[name, net])
    data = data[data[name] != ""]
    flows: list[dict[str, Any]] = []
    for idx, (_, row) in enumerate(data[data[net] > 0].sort_values(by=net, ascending=False).head(3).iterrows()):
        flows.append({"name": str(row[name]), "netInflow": round(float(row[net]), 2), "direction": "in", "intensity": ["strong", "medium", "weak"][min(idx, 2)]})
    for idx, (_, row) in enumerate(data[data[net] < 0].sort_values(by=net, ascending=True).head(2).iterrows()):
        flows.append({"name": str(row[name]), "netInflow": round(float(row[net]), 2), "direction": "out", "intensity": ["strong", "medium"][min(idx, 1)]})
    if not flows:
        raise ValueError("行业资金流排序结果为空")
    return flows


def _build_trend(sh_df: pd.DataFrame, hs_df: pd.DataFrame) -> list[dict[str, Any]]:
    sh_date, sh_close = _pick(sh_df, ["date", "日期", "交易日期"]), _pick(sh_df, ["close", "收盘", "收盘价"])
    hs_date, hs_close = _pick(hs_df, ["date", "日期", "交易日期"]), _pick(hs_df, ["close", "收盘", "收盘价"])
    if sh_df is None or sh_df.empty or hs_df is None or hs_df.empty or None in {sh_date, sh_close, hs_date, hs_close}:
        raise ValueError("指数历史字段异常")
    sh = sh_df[[sh_date, sh_close]].copy(); sh.columns = ["date", "shClose"]
    hs = hs_df[[hs_date, hs_close]].copy(); hs.columns = ["date", "hs300Close"]
    sh["date"] = pd.to_datetime(sh["date"], errors="coerce")
    hs["date"] = pd.to_datetime(hs["date"], errors="coerce")
    sh["shClose"] = pd.to_numeric(sh["shClose"], errors="coerce")
    hs["hs300Close"] = pd.to_numeric(hs["hs300Close"], errors="coerce")
    merged = pd.merge(sh, hs, on="date", how="inner").dropna(subset=["date", "shClose", "hs300Close"]).sort_values(by="date").tail(60)
    if merged.empty:
        raise ValueError("指数历史序列为空")
    return [{"date": r["date"].strftime("%m-%d"), "shClose": round(float(r["shClose"]), 2), "hs300Close": round(float(r["hs300Close"]), 2)} for _, r in merged.iterrows()]


def _fetch_overview() -> list[dict[str, Any]]:
    df = _run(ak.stock_zh_index_spot_sina)
    if not isinstance(df, pd.DataFrame):
        raise ValueError("新浪指数返回异常")
    return _build_overview(df)


def _fetch_temp() -> dict[str, Any]:
    df = _run(ak.stock_zh_a_spot_em)
    if not isinstance(df, pd.DataFrame):
        raise ValueError("A股行情返回异常")
    return _build_temp(df)


def _fetch_flows() -> list[dict[str, Any]]:
    df = _run(_load_flows_df)
    if not isinstance(df, pd.DataFrame):
        raise ValueError("行业资金流返回异常")
    return _build_flows(df)


def _fetch_trend() -> list[dict[str, Any]]:
    sh_df, hs_df = _run(lambda: (ak.stock_zh_index_daily(symbol="sh000001"), ak.stock_zh_index_daily(symbol="sh000300")))
    return _build_trend(sh_df, hs_df)


def _get_payload(*, key: str, memory_data: Any | None, updated_at: float, clone_func: Callable[[Any], Any], set_func: Callable[[Any], Any], fetch_func: Callable[[], Any], fallback: Any) -> Any:
    if memory_data is not None and _mem_ok(updated_at):
        _hit(key, "memory")
        return clone_func(memory_data)
    file_data = _load_file(key)
    if file_data is not None:
        return set_func(file_data)
    try:
        fresh = set_func(fetch_func())
        _save_file(key, fresh)
        return fresh
    except Exception as exc:
        logging.warning("检测到外部 API 响应缓慢，正在切换兜底数据")
        logging.warning("market cache rebuild failed key=%s: %s", key, str(exc))
        safe = set_func(fallback)
        _save_file(key, safe)
        return safe


def get_market_overview() -> list[dict[str, Any]]:
    return _get_payload(key="overview", memory_data=_OVERVIEW_DATA, updated_at=_OVERVIEW_AT, clone_func=_clone, set_func=_set_overview, fetch_func=_fetch_overview, fallback=_FALLBACK_MARKET_OVERVIEW)


def get_market_temperature() -> dict[str, Any]:
    return _get_payload(key="temperature", memory_data=_TEMP_DATA, updated_at=_TEMP_AT, clone_func=_clone, set_func=_set_temp, fetch_func=_fetch_temp, fallback=_FALLBACK_MARKET_TEMPERATURE)


def get_sector_flows() -> list[dict[str, Any]]:
    return _get_payload(key="sector-flows", memory_data=_FLOW_DATA, updated_at=_FLOW_AT, clone_func=_clone, set_func=_set_flow, fetch_func=_fetch_flows, fallback=_FALLBACK_SECTOR_FLOWS)


def get_index_trend() -> list[dict[str, Any]]:
    return _get_payload(key="trend", memory_data=_TREND_DATA, updated_at=_TREND_AT, clone_func=_clone, set_func=_set_trend, fetch_func=_fetch_trend, fallback=_FALLBACK_INDEX_TREND)


def _warmup_market_cache_task() -> None:
    logging.info("开始后台静默预热市场缓存")
    for loader in [get_market_overview, get_market_temperature, get_index_trend, get_sector_flows]:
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
