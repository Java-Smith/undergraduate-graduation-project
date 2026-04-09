"""市场看板相关路由。"""

from flask import Blueprint

from services.market_service import get_market_overview
from utils.response import success_response


market_bp = Blueprint("market", __name__)


@market_bp.get("/market/overview")
def get_market_overview_api():
    """获取市场看板的大盘指数概览。"""
    overview_data = get_market_overview()
    return success_response(data=overview_data, msg="获取成功")
