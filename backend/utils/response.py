from typing import Any, Optional

from flask import Response, jsonify


class ApiResponse:
    """统一响应封装类。

    所有接口都应通过该类返回，保证响应格式稳定：
    {"code": 200/400/500, "msg": "提示信息", "data": ...}
    """

    @staticmethod
    def success(data: Any = None, msg: str = "success", code: int = 200) -> tuple[Response, int]:
        """成功响应。"""
        return jsonify({"code": code, "msg": msg, "data": data}), code

    @staticmethod
    def error(msg: str = "error", code: int = 500, data: Optional[Any] = None) -> tuple[Response, int]:
        """失败响应。"""
        return jsonify({"code": code, "msg": msg, "data": data}), code


def success_response(data: Any = None, msg: str = "success", code: int = 200) -> tuple[Response, int]:
    """函数式成功响应封装（便于旧代码平滑调用）。"""
    return ApiResponse.success(data=data, msg=msg, code=code)


def error_response(msg: str = "error", code: int = 500, data: Optional[Any] = None) -> tuple[Response, int]:
    """函数式错误响应封装（便于旧代码平滑调用）。"""
    return ApiResponse.error(msg=msg, code=code, data=data)
