class BusinessError(Exception):
    """业务异常：用于可预期的业务失败场景。"""


class ExternalAPIError(Exception):
    """外部服务异常：用于 AKShare、LLM 等第三方服务失败场景。"""
