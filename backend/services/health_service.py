"""健康检查相关业务逻辑。"""

from typing import Dict


def get_health_status() -> Dict[str, str]:
    """返回服务健康状态。"""
    return {"status": "ok"}
