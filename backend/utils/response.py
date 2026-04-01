from typing import Any

from flask import jsonify


def success_response(data: Any = None, msg: str = "success", code: int = 200):
    """统一成功响应。"""
    return jsonify({"code": code, "msg": msg, "data": data}), code


def error_response(msg: str = "error", code: int = 500, data: Any = None):
    """统一错误响应。"""
    return jsonify({"code": code, "msg": msg, "data": data}), code
