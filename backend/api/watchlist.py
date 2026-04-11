"""自选基金相关路由（SQLite 持久化，单用户模式）。"""

from __future__ import annotations

import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from flask import Blueprint, request

from database.models import FundWatchlist
from utils.response import error_response, success_response

watchlist_bp = Blueprint("watchlist", __name__)

_DEMO_USER_ID = "demo_user"
_BASE_DIR = Path(__file__).resolve().parent.parent
_DB_PATH = _BASE_DIR / "database" / "fund_analysis.db"


def _get_connection() -> sqlite3.Connection:
    connection = sqlite3.connect(_DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def _ensure_watchlist_table(connection: sqlite3.Connection) -> None:
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS fund_watchlist (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fund_code TEXT NOT NULL,
            fund_name TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
        """
    )


def _build_watchlist_model(row: sqlite3.Row) -> FundWatchlist:
    return FundWatchlist(
        fund_code=str(row["fund_code"]),
        fund_name=str(row["fund_name"]),
        created_at=str(row["created_at"]),
    )


def _serialize_watchlist_rows(rows: list[sqlite3.Row]) -> list[dict[str, Any]]:
    serialized_items: list[dict[str, Any]] = []
    for row in rows:
        model_item = _build_watchlist_model(row)
        serialized_items.append(
            {
                "fundCode": model_item.fund_code,
                "fundName": model_item.fund_name,
                "addedAt": model_item.created_at,
            }
        )
    return serialized_items


def _query_watchlist(connection: sqlite3.Connection, user_id: str) -> list[dict[str, Any]]:
    # 当前为单用户模式，所有记录均视为 user_id 对应的数据。
    _ = user_id
    cursor = connection.execute(
        """
        SELECT fund_code, fund_name, created_at
        FROM fund_watchlist
        ORDER BY datetime(created_at) DESC, id DESC
        """
    )
    rows = cursor.fetchall()
    return _serialize_watchlist_rows(rows)


@watchlist_bp.get("/watchlist")
def get_watchlist_api():
    """获取单用户自选基金列表。"""
    user_id = _DEMO_USER_ID

    try:
        with _get_connection() as connection:
            _ensure_watchlist_table(connection)
            watchlist_data = _query_watchlist(connection, user_id=user_id)
    except sqlite3.Error:
        return error_response(msg="获取自选列表失败", code=500)

    return success_response(
        data={"userId": user_id, "items": watchlist_data},
        msg="获取自选列表成功",
    )


@watchlist_bp.post("/watchlist")
def add_watchlist_api():
    """添加基金到单用户自选列表。"""
    user_id = _DEMO_USER_ID
    payload = request.get_json(silent=True) or {}
    fund_code = str(payload.get("fundCode", "")).strip()
    fund_name = str(payload.get("fundName", "")).strip()

    if not fund_code:
        return error_response(msg="fundCode 不能为空", code=400)
    if not fund_name:
        return error_response(msg="fundName 不能为空", code=400)

    created_at = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")

    try:
        with _get_connection() as connection:
            _ensure_watchlist_table(connection)

            existing = connection.execute(
                "SELECT id FROM fund_watchlist WHERE fund_code = ?",
                (fund_code,),
            ).fetchone()
            if existing:
                watchlist_data = _query_watchlist(connection, user_id=user_id)
                return success_response(
                    data={"userId": user_id, "items": watchlist_data},
                    msg="该基金已在自选列表中",
                )

            connection.execute(
                """
                INSERT INTO fund_watchlist (fund_code, fund_name, created_at)
                VALUES (?, ?, ?)
                """,
                (fund_code, fund_name, created_at),
            )
            connection.commit()

            watchlist_data = _query_watchlist(connection, user_id=user_id)
    except sqlite3.Error:
        return error_response(msg="添加自选失败", code=500)

    return success_response(
        data={"userId": user_id, "items": watchlist_data},
        msg="添加自选成功",
    )


@watchlist_bp.delete("/watchlist/<code>")
def delete_watchlist_api(code: str):
    """从单用户自选列表中移除基金。"""
    user_id = _DEMO_USER_ID
    fund_code = code.strip()

    if not fund_code:
        return error_response(msg="基金代码不能为空", code=400)

    try:
        with _get_connection() as connection:
            _ensure_watchlist_table(connection)
            cursor = connection.execute(
                "DELETE FROM fund_watchlist WHERE fund_code = ?",
                (fund_code,),
            )
            connection.commit()

            if cursor.rowcount == 0:
                return error_response(msg="该基金不在自选列表中", code=400)

            watchlist_data = _query_watchlist(connection, user_id=user_id)
    except sqlite3.Error:
        return error_response(msg="移除自选失败", code=500)

    return success_response(
        data={"userId": user_id, "items": watchlist_data},
        msg="移除自选成功",
    )
