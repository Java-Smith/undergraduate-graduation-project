"""智能市场快照服务（Mock 骨架）。"""

from __future__ import annotations

import time
from typing import Any


def _format_percent(value: float) -> str:
    return f"{value * 100:.2f}%"


def _calc_heat_score(temp_data: dict[str, Any]) -> int:
    advance = int(temp_data.get("advanceCount", 0))
    decline = int(temp_data.get("declineCount", 0))
    flat = int(temp_data.get("flatCount", 0))
    total = advance + decline + flat
    if total <= 0:
        return 50
    score = round((advance / total) * 100)
    return max(0, min(100, score))


def _calc_heat_level(heat_score: int) -> str:
    if heat_score >= 75:
        return "偏热"
    if heat_score <= 35:
        return "偏冷"
    return "中性"


def generate_market_snapshot(
    overview_data: list[dict[str, Any]],
    temp_data: dict[str, Any],
    flow_data: list[dict[str, Any]],
) -> dict[str, Any]:
    """生成智能市场快照（当前为 Mock 逻辑）。"""
    time.sleep(2)

    safe_overview = overview_data if isinstance(overview_data, list) else []
    safe_flows = flow_data if isinstance(flow_data, list) else []
    safe_temp = temp_data if isinstance(temp_data, dict) else {}

    dominant_index = "暂无数据"
    if safe_overview:
        sorted_indexes = sorted(
            safe_overview,
            key=lambda item: float(item.get("changeRate", 0.0)),
            reverse=True,
        )
        top_index = sorted_indexes[0]
        dominant_index = f"{top_index.get('name', '未知指数')} · {float(top_index.get('changeRate', 0.0)):+.2f}%"

    heat_score = _calc_heat_score(safe_temp)
    heat_level = _calc_heat_level(heat_score)

    inflows = [item for item in safe_flows if str(item.get("direction")) == "in"]
    outflows = [item for item in safe_flows if str(item.get("direction")) == "out"]

    style_bias = "市场风格中性，建议关注景气与估值匹配度。"
    if inflows:
        top_in = inflows[0]
        style_bias = (
            f"资金当前偏好 {top_in.get('name', '优势行业')}，"
            f"净流入约 {float(top_in.get('netInflow', 0.0)) / 1e8:.2f} 亿元。"
        )

    risk_hint = "情绪中性，可保持均衡配置并控制追涨节奏。"
    if heat_score >= 75:
        risk_hint = "情绪偏热，短线波动放大，建议分批止盈并降低追高仓位。"
    elif heat_score <= 35:
        risk_hint = "情绪偏冷，建议优先关注现金流稳健与低估值方向。"

    if outflows:
        top_out = outflows[0]
        risk_hint = (
            f"{risk_hint} 同时需警惕 {top_out.get('name', '弱势行业')} 资金流出延续。"
        )

    ratio_value = float(safe_temp.get("advanceDeclineRatio", 1.0))

    return {
        "dominantIndex": dominant_index,
        "sentiment": {
            "level": heat_level,
            "score": heat_score,
            "advanceDeclineRatio": ratio_value,
            "comment": f"当前涨跌比约 {ratio_value:.2f}:1，情绪判断为{heat_level}。",
        },
        "styleBias": style_bias,
        "riskHint": risk_hint,
        "generatedAt": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime()),
    }
