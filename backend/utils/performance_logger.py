"""性能打点日志工具。"""

from __future__ import annotations

import os
import time

_LOG_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "logs")
_LOG_FILE_PATH = os.path.join(_LOG_DIR, "performance.log")


def _append_log_line(log_line: str) -> None:
    try:
        os.makedirs(_LOG_DIR, exist_ok=True)
        with open(_LOG_FILE_PATH, "a", encoding="utf-8") as log_file:
            log_file.write(f"{log_line}\n")
    except Exception:
        return


def log_cache_performance(endpoint: str, status: str) -> None:
    timestamp = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
    _append_log_line(
        f"[PERFORMANCE] [CACHE] Time: {timestamp} | Endpoint: {endpoint} | Status: {status}"
    )


def log_sse_performance(task: str, ttft_seconds: float, total_seconds: float) -> None:
    timestamp = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
    _append_log_line(
        f"[PERFORMANCE] [SSE] Time: {timestamp} | Task: {task} | TTFT: {ttft_seconds:.4f}s | Total: {total_seconds:.4f}s"
    )
