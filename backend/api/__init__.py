"""路由层（Controller）包。

职责：
1. 接收请求参数。
2. 调用 services 层执行业务逻辑。
3. 返回统一响应结构。
"""

from flask import Flask

from .fund import fund_bp
from .health import health_bp
from .market import market_bp
from .watchlist import watchlist_bp


def register_blueprints(app: Flask) -> None:
    """集中注册所有蓝图，便于后续扩展接口模块。"""
    app.register_blueprint(health_bp, url_prefix="/api")
    app.register_blueprint(fund_bp, url_prefix="/api")
    app.register_blueprint(market_bp, url_prefix="/api")
    app.register_blueprint(watchlist_bp, url_prefix="/api")
