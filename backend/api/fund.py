"""基金相关路由。"""

from flask import Blueprint, Response, request, stream_with_context

from services.fund_service import get_fund_base_info
from services.llm_service import chat_with_fund_advisor
from utils.response import error_response, success_response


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


@fund_bp.route("/fund/chat", methods=["POST"])
def fund_chat():
    """基金 AI 多轮对话接口（SSE 流式输出）。"""
    payload = request.get_json(silent=True) or {}

    fund_code = str(payload.get("fundCode", "")).strip()
    chat_history = payload.get("history", [])
    new_message = str(payload.get("message", "")).strip()

    if not fund_code:
        return error_response(msg="fundCode 不能为空", code=400)

    if not isinstance(chat_history, list):
        return error_response(msg="history 必须为数组", code=400)

    if not new_message:
        return error_response(msg="message 不能为空", code=400)

    try:
        fund_context = get_fund_base_info(fund_code, include_ai_analysis=False)
        advisor_reply_generator = chat_with_fund_advisor(
            fund_context=fund_context,
            chat_history=chat_history,
            new_message=new_message,
        )
    except Exception:
        return error_response(msg="基金对话服务异常，请稍后再试", code=500)

    return Response(
        stream_with_context(advisor_reply_generator),
        mimetype="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )
