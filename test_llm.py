"""Standalone LLM connectivity test script."""

from __future__ import annotations

import os
import time
import traceback
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator
from urllib.parse import urljoin

import requests
from openai import OpenAI

PROXY_ENV_KEYS = ("HTTP_PROXY", "HTTPS_PROXY", "http_proxy", "https_proxy")
DEFAULT_TIMEOUT_SECONDS = 60.0
DEFAULT_MODEL = "deepseek-v3.2"
DEFAULT_PROVIDER = "vectorengine"


def load_env_file(env_path: Path) -> None:
    if not env_path.exists():
        print(f".env not found: {env_path}")
        return

    print(f"Loaded env file: {env_path}")
    for line in env_path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, value = stripped.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key:
            os.environ[key] = value


def mask_secret(value: str) -> str:
    if not value:
        return ""
    if len(value) <= 8:
        return "****"
    return f"{value[:4]}****{value[-4:]}"


def build_chat_completions_url(base_url: str) -> str:
    return urljoin(base_url.rstrip("/") + "/", "chat/completions")


@contextmanager
def proxy_mode(mode: str) -> Iterator[None]:
    original_values = {key: os.environ.get(key) for key in PROXY_ENV_KEYS}
    try:
        if mode == "disabled":
            for key in PROXY_ENV_KEYS:
                os.environ.pop(key, None)
        elif mode == "forced-clash-7897":
            proxy_url = "http://127.0.0.1:7897"
            for key in PROXY_ENV_KEYS:
                os.environ[key] = proxy_url
        yield
    finally:
        for key, value in original_values.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value


def print_proxy_env() -> None:
    for key in PROXY_ENV_KEYS:
        print(f"{key}: {os.environ.get(key, '<EMPTY>')}")


def run_raw_post_test(api_key: str, request_url: str, model: str) -> None:
    print("-- raw requests.post test --")
    started_at = time.perf_counter()
    try:
        response = requests.post(
            request_url,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": model,
                "messages": [
                    {"role": "system", "content": "你是一个简洁的连通性测试助手。"},
                    {"role": "user", "content": "请回复：LLM 连接测试成功。"},
                ],
                "stream": False,
            },
            timeout=DEFAULT_TIMEOUT_SECONDS,
        )
        elapsed = time.perf_counter() - started_at
        print(f"Raw elapsed seconds: {elapsed:.3f}")
        print(f"Raw status code: {response.status_code}")
        print(f"Raw response text: {response.text[:1500]}")
    except Exception as exc:
        elapsed = time.perf_counter() - started_at
        print(f"Raw elapsed seconds before error: {elapsed:.3f}")
        print(f"Raw error type: {type(exc).__name__}")
        print(f"Raw error repr: {repr(exc)}")
        traceback.print_exc()


def run_openai_sdk_test(api_key: str, base_url: str, model: str) -> None:
    print("-- openai sdk test --")
    started_at = time.perf_counter()
    try:
        client = OpenAI(
            api_key=api_key,
            base_url=base_url,
            timeout=DEFAULT_TIMEOUT_SECONDS,
            max_retries=0,
        )
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "你是一个简洁的连通性测试助手。"},
                {"role": "user", "content": "请回复：LLM 连接测试成功。"},
            ],
            stream=False,
        )
        elapsed = time.perf_counter() - started_at
        content = response.choices[0].message.content if response.choices else ""
        print(f"SDK elapsed seconds: {elapsed:.3f}")
        print("SDK response:")
        print(content)
    except Exception as exc:
        elapsed = time.perf_counter() - started_at
        print(f"SDK elapsed seconds before error: {elapsed:.3f}")
        print(f"SDK error type: {type(exc).__name__}")
        print(f"SDK error repr: {repr(exc)}")
        traceback.print_exc()


def run_single_test(label: str, api_key: str, base_url: str, model: str) -> None:
    print(f"\n========== TEST: {label} ==========")
    print_proxy_env()
    request_url = build_chat_completions_url(base_url)
    print(f"Request URL: {request_url}")
    run_raw_post_test(api_key=api_key, request_url=request_url, model=model)
    run_openai_sdk_test(api_key=api_key, base_url=base_url, model=model)


def main() -> None:
    load_env_file(Path(".env"))
    load_env_file(Path("backend") / ".env")

    api_key = os.getenv("API_KEY", "").strip()
    base_url = os.getenv("BASE_URL", "").strip()
    provider = os.getenv("LLM_PROVIDER", DEFAULT_PROVIDER).strip() or DEFAULT_PROVIDER
    model = os.getenv("LLM_MODEL", DEFAULT_MODEL).strip() or DEFAULT_MODEL

    print("\n========== LLM connectivity test ==========")
    print(f"LLM_PROVIDER: {provider}")
    print(f"BASE_URL: {base_url or '<EMPTY>'}")
    print(f"API_KEY: {mask_secret(api_key) or '<EMPTY>'}")
    print(f"LLM_MODEL: {model}")
    print(f"Timeout seconds: {DEFAULT_TIMEOUT_SECONDS}")

    if not api_key or not base_url:
        print("Missing API_KEY or BASE_URL in .env")
        return

    for mode, label in (
        ("env", "use-env-proxy"),
        ("forced-clash-7897", "force-clash-7897"),
        ("disabled", "disable-proxy-direct"),
    ):
        with proxy_mode(mode):
            run_single_test(label=label, api_key=api_key, base_url=base_url, model=model)


if __name__ == "__main__":
    main()
