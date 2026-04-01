"""SQLite 轻量数据模型定义（无 ORM 版本）。"""

from dataclasses import dataclass


@dataclass
class FundWatchlist:
    """自选基金模型。"""

    fund_code: str
    fund_name: str
    created_at: str
