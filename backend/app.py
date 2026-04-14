import os

os.environ["http_proxy"] = ""
os.environ["https_proxy"] = ""
os.environ["HTTP_PROXY"] = ""
os.environ["HTTPS_PROXY"] = ""
os.environ["NO_PROXY"] = "*"

from flask import Flask  # noqa: E402
from flask_cors import CORS  # noqa: E402

from api import register_blueprints  # noqa: E402
from services.market_service import start_market_cache_warmup  # noqa: E402
from utils.exceptions import BusinessError, ExternalAPIError  # noqa: E402
from utils.response import error_response  # noqa: E402


def create_app() -> Flask:
    """Flask 应用工厂。

    架构职责说明：
    - app.py：应用装配层（创建应用、注册蓝图、中间件、全局错误处理）。
    - api/：路由层，处理请求参数与响应，不承载复杂业务。
    - services/：业务层，执行业务逻辑与外部服务调用。
    - utils/：通用工具层，提供统一响应、异常类型等能力。
    - database/：数据层，存放 SQLite 初始化脚本与模型。
    """
    app = Flask(__name__)

    # 配置跨域，允许前端开发服务访问。
    CORS(
        app,
        resources={r"/api/*": {"origins": ["http://localhost:5173"]}},
        supports_credentials=True,
    )

    # 注册所有 API 蓝图。
    register_blueprints(app)

    # 启动市场双级缓存后台预热，尽量减少首屏冷启动等待。
    start_market_cache_warmup()

    # 业务异常：通常由参数校验、业务规则触发。
    @app.errorhandler(BusinessError)
    def handle_business_error(exc: BusinessError):
        return error_response(msg=str(exc), code=400)

    # 外部服务异常：AKShare、LLM 等第三方依赖失败时统一处理。
    @app.errorhandler(ExternalAPIError)
    def handle_external_api_error(exc: ExternalAPIError):
        return error_response(msg=str(exc), code=500)

    # 全局兜底：避免 Flask 因未捕获异常崩溃。
    @app.errorhandler(Exception)
    def handle_unexpected_error(_: Exception):
        return error_response(msg="系统异常，请稍后重试", code=500)

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True, threaded=True)
