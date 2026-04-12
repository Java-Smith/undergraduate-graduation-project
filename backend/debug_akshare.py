"""
AKShare 基金持仓调试脚本。

运行方式（请先激活 backend 虚拟环境）：
Windows PowerShell:
python backend/debug_akshare.py 005827

或先进入 backend 目录后执行：
python debug_akshare.py 005827
"""

from __future__ import annotations

import sys
from datetime import datetime

import akshare as ak
import pandas as pd


DEFAULT_FUND_CODE = "005827"


def load_fund_portfolio_dataframe(fund_code: str) -> tuple[pd.DataFrame | None, int | None]:
    """按当年/前一年/前两年顺序拉取第一份非空持仓明细。"""
    current_year = datetime.now().year
    candidate_years = [current_year, current_year - 1, current_year - 2]

    for year in candidate_years:
        try:
            dataframe = ak.fund_portfolio_hold_em(symbol=fund_code, date=year)
        except Exception as exc:
            print(f"[WARN] 拉取 {year} 年持仓失败: {exc}")
            continue

        if dataframe is None or dataframe.empty:
            print(f"[INFO] {year} 年持仓为空，继续尝试更早年份")
            continue

        return dataframe, year

    return None, None


def main() -> None:
    fund_code = sys.argv[1].strip() if len(sys.argv) > 1 else DEFAULT_FUND_CODE
    if not fund_code:
        print("基金代码不能为空")
        return

    print(f"=== 开始调试基金持仓接口，基金代码: {fund_code} ===")
    dataframe, resolved_year = load_fund_portfolio_dataframe(fund_code)

    if dataframe is None or resolved_year is None:
        print("未获取到任何持仓明细数据。")
        return

    print(f"命中年份: {resolved_year}")
    print(f"DataFrame shape: {dataframe.shape}")
    print(f"DataFrame columns: {list(dataframe.columns)}")
    print("=== 原始 DataFrame 完整输出开始 ===")
    print(dataframe.to_string())
    print("=== 原始 DataFrame 完整输出结束 ===")


if __name__ == "__main__":
    main()
