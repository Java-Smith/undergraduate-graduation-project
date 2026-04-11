"""基金相关路由。"""

from flask import Blueprint

from services.fund_service import get_fund_base_info
from utils.response import success_response


fund_bp = Blueprint("fund", __name__)


@fund_bp.route("/fund/info/<code>", methods=["GET"])
def get_fund_info(code: str):
    """根据基金代码获取基金概况信息。"""
    fund_base_info = get_fund_base_info(code)
    return success_response(data=fund_base_info, msg="获取基金信息成功")


@fund_bp.route("/fund/detail/<code>", methods=["GET"])
def get_fund_detail(code: str):
    """根据基金代码获取基金详情（含持仓与行业分布）。"""
    fund_detail = get_fund_base_info(code)
    return success_response(data=fund_detail, msg="获取基金详情成功")
