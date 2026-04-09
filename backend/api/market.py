"""市场看板相关路由。"""

from flask import Blueprint

from services.llm_service import generate_market_snapshot
from services.market_service import (
    get_index_trend,
    get_market_overview,
    get_market_temperature,
    get_sector_flows,
)
from utils.response import success_response


market_bp = Blueprint("market", __name__)


@market_bp.get("/market/overview")
def get_market_overview_api():
    """获取市场看板的大盘指数概览。"""
    overview_data = get_market_overview()
    return success_response(data=overview_data, msg="获取成功")


@market_bp.get("/market/trend")
def get_market_trend_api():
    """获取市场看板指数走势图。"""
    trend_data = get_index_trend()
    return success_response(data=trend_data, msg="获取成功")


@market_bp.get("/market/temperature")
def get_market_temperature_api():
    """获取市场温度计数据。"""
    temperature_data = get_market_temperature()
    return success_response(data=temperature_data, msg="获取成功")


@market_bp.get("/market/sector-flows")
def get_sector_flows_api():
    """获取行业资金流向数据。"""
    sector_flows_data = get_sector_flows()
    return success_response(data=sector_flows_data, msg="获取成功")


@market_bp.get("/market/analysis")
def get_market_analysis_api():
    """获取智能市场快照（当前为 Mock 分析骨架）。"""
    overview_data = get_market_overview()
    temperature_data = get_market_temperature()
    sector_flows_data = get_sector_flows()
    analysis_data = generate_market_snapshot(
        overview_data=overview_data,
        temp_data=temperature_data,
        flow_data=sector_flows_data,
    )
    return success_response(data=analysis_data, msg="获取成功")
