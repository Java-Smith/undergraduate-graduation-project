"""健康检查路由。"""

from flask import Blueprint

from services.health_service import get_health_status
from utils.response import success_response


health_bp = Blueprint("health", __name__)


@health_bp.get("/health")
def health_check():
    """基础健康检查接口。

    返回值遵循统一结构：
    {"code": 200, "msg": "success", "data": {"status": "ok"}}
    """
    health_data = get_health_status()
    return success_response(data=health_data)
