"""大模型服务：兼容 OpenAI 格式中转 API。"""

from __future__ import annotations

import json
import logging
import os
import time
from typing import Any, Generator

from dotenv import load_dotenv
from openai import APITimeoutError, OpenAI, RateLimitError

from utils.performance_logger import log_sse_performance

logger = logging.getLogger(__name__)

load_dotenv()

_AI_FALLBACK_TEXT = "AI分析师当前请求拥挤或网络异常，请稍后再试。"
_AI_SSE_DONE_EVENT = "data: [DONE]\n\n"
_AI_TIMEOUT_SECONDS = 60.0
_AI_JSON_TIMEOUT_SECONDS = 30.0
_API_KEY = os.getenv("API_KEY", "").strip()
_BASE_URL = os.getenv("BASE_URL", "").strip()
_LLM_PROVIDER = os.getenv("LLM_PROVIDER", "vectorengine").strip() or "vectorengine"
_LLM_MODEL = os.getenv("LLM_MODEL", "deepseek-v3.2").strip() or "deepseek-v3.2"

_client: OpenAI | None = None
if _API_KEY and _BASE_URL:
    try:
        _client = OpenAI(
            api_key=_API_KEY,
            base_url=_BASE_URL,
            timeout=_AI_TIMEOUT_SECONDS,
            max_retries=0,
        )
    except Exception:
        _client = None


def is_llm_client_ready() -> bool:
    return _client is not None


def run_llm_json_completion(*, system_prompt: str, user_prompt: str, fallback_text: str) -> str:
    if _client is None:
        return fallback_text
    try:
        response = _client.chat.completions.create(
            model=_LLM_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            stream=False,
            timeout=_AI_JSON_TIMEOUT_SECONDS,
            response_format={"type": "json_object"},
        )
        content = str(response.choices[0].message.content or "").strip()
        return content or fallback_text
    except Exception:
        return fallback_text


def _build_sse_chunk(chunk_text: str) -> str:
    return f"data: {json.dumps({'chunk': chunk_text}, ensure_ascii=False)}\n\n"


def _get_llm_error_message(exc: Exception) -> str:
    error_text = str(exc)
    if isinstance(exc, RateLimitError) or "429" in error_text or "上游负载已饱和" in error_text:
        return "真实大模型服务当前上游负载已饱和，请稍后重试，或切换模型服务商/模型分组。"
    if isinstance(exc, APITimeoutError) or "timed out" in error_text.lower() or "timeout" in error_text.lower():
        return "真实大模型服务响应超时，可能是校园网、代理节点或模型排队较慢，请切换代理节点或稍后重试。"
    return "真实大模型服务当前不可用，请检查 API Key、BASE_URL、代理配置或稍后重试。"


def _format_percent(value: float) -> str:
    return f"{value * 100:.2f}%"



def _trim_fund_context_for_llm(fund_data: dict[str, Any]) -> dict[str, Any]:
    safe_fund_data = dict(fund_data) if isinstance(fund_data, dict) else {}
    net_worth_trend = safe_fund_data.get("net_worth_trend")
    if isinstance(net_worth_trend, list):
        safe_fund_data["net_worth_trend"] = net_worth_trend[-60:]
    return safe_fund_data


def _build_fund_metrics_text(fund_data: dict[str, Any]) -> str:
    name = str(fund_data.get("name", "未知基金")).strip() or "未知基金"
    code = str(fund_data.get("code", "")).strip() or "未知代码"
    nav = float(fund_data.get("nav", 0.0))
    daily_growth_rate = float(fund_data.get("dailyGrowthRate", 0.0))
    one_year_return = float(fund_data.get("oneYearReturn", 0.0))
    annualized_volatility = float(fund_data.get("annualizedVolatility", 0.0))
    sharpe_ratio = float(fund_data.get("sharpeRatio", 0.0))
    max_drawdown = float(fund_data.get("maxDrawdown", 0.0))
    metric_window = fund_data.get("metricWindow", {})
    metric_label = "近一年"
    metric_start = ""
    metric_end = ""
    metric_trading_days = 0
    metric_source_label = "日收益率复利累乘虚拟复权净值口径"
    if isinstance(metric_window, dict):
        metric_label = str(metric_window.get("label", "近一年")).strip() or "近一年"
        metric_start = str(metric_window.get("startDate", "")).strip()
        metric_end = str(metric_window.get("endDate", "")).strip()
        metric_trading_days = int(metric_window.get("tradingDays", 0) or 0)
        metric_source_label = str(
            metric_window.get("sourceLabel", "日收益率复利累乘虚拟复权净值口径")
        ).strip() or "日收益率复利累乘虚拟复权净值口径"
    metric_period_text = (
        f"{metric_label}（{metric_start} 至 {metric_end}，{metric_trading_days} 个净值点）"
        if metric_start and metric_end
        else metric_label
    )
    return (
        f"基金名称：{name}\n基金代码：{code}\n当前单位净值：{nav:.4f}\n"
        f"日增长率：{_format_percent(daily_growth_rate)}\n"
        f"指标计算窗口：{metric_period_text}\n"
        f"窗口收益率：{_format_percent(one_year_return)}\n"
        f"窗口年化波动率：{_format_percent(annualized_volatility)}\n"
        f"窗口夏普比率：{sharpe_ratio:.4f}\n窗口最大回撤：{_format_percent(max_drawdown)}"
    )


def _extract_holding_summary(fund_context: dict[str, Any]) -> tuple[str, str, str, bool, bool]:
    safe_holding = fund_context.get("fundHolding", {}) if isinstance(fund_context, dict) else {}
    positions = safe_holding.get("positions", []) if isinstance(safe_holding, dict) else []
    industries = safe_holding.get("industryDistribution", []) if isinstance(safe_holding, dict) else []
    holding_message = str(safe_holding.get("message", "")).strip() if isinstance(safe_holding, dict) else ""
    top_positions: list[str] = []
    top_industries: list[str] = []
    has_hidden_position_data = False
    has_hidden_industry_data = False

    if isinstance(positions, list):
        for item in positions[:10]:
            if not isinstance(item, dict):
                continue
            stock_name = str(item.get("stockName", "")).strip()
            stock_code = str(item.get("stockCode", "")).strip()
            ratio = str(item.get("positionRatio", "")).strip()
            if any(not value or value == "未披露" for value in (stock_name, stock_code, ratio)):
                has_hidden_position_data = True
            if not stock_name or stock_name == "未披露":
                continue
            stock_label = f"{stock_name}（{stock_code}）" if stock_code and stock_code != "未披露" else stock_name
            ratio_label = f"{ratio}%" if ratio and ratio != "未披露" else "占比待披露"
            top_positions.append(f"- {stock_label}：{ratio_label}")

    if isinstance(industries, list):
        for item in industries[:8]:
            if not isinstance(item, dict):
                continue
            industry_name = str(item.get("name", "")).strip()
            ratio = str(item.get("value", "")).strip()
            if not industry_name or industry_name == "未披露" or not ratio:
                has_hidden_industry_data = True
                continue
            top_industries.append(f"- {industry_name}：{ratio}%")

    positions_text = "\n".join(top_positions) if top_positions else (
        "受限于最新定期报告的披露窗口，暂未获取到最新重仓明细。"
        "回答资产配置相关问题时，应基于近期净值表现、回撤特征与已知行业暴露进行审慎推断。"
    )
    industries_text = "\n".join(top_industries) if top_industries else (
        "受限于最新定期报告的披露窗口，暂未获取到最新行业分布。"
        "回答配置问题时，应结合净值弹性、回撤控制与重仓股特征进行间接分析。"
    )
    return positions_text, industries_text, holding_message or "当前未返回额外备注。", has_hidden_position_data, has_hidden_industry_data


def _clean_chat_history(chat_history: list[dict[str, Any]]) -> list[dict[str, str]]:
    safe_history = chat_history if isinstance(chat_history, list) else []
    cleaned_history: list[dict[str, str]] = []
    for item in safe_history[-20:]:
        if not isinstance(item, dict):
            continue
        role_raw = str(item.get("role", "")).strip().lower()
        role = "assistant" if role_raw in ("assistant", "ai") else "user" if role_raw == "user" else ""
        content = str(item.get("content", "")).strip()
        if role and content:
            cleaned_history.append({"role": role, "content": content})
    return cleaned_history


def _get_markdown_format_rules() -> str:
    return (
        "【Markdown格式硬性要求】\n"
        "1. 必须使用标准 Markdown，不允许用空格、Tab 或全角空格模拟表格。\n"
        "2. 凡是出现指标对比、风险指标、观察重点、建议清单中的二维信息，必须使用标准 Markdown 表格。\n"
        "3. Markdown 表格必须包含表头行、分隔行和数据行，例如：\n"
        "| 指标 | 观察重点 |\n|---|---|\n| 最大回撤 | 观察是否接近历史高位 |\n"
        "4. 一级/二级标题必须使用 ## 或 ###，列表必须使用 -，禁止输出纯文本对齐表格。\n"
    )


def _stream_chat_completion(messages: list[dict[str, str]], task_type: str) -> Generator[str, None, None]:
    started_at = time.time()
    first_chunk_at: float | None = None

    if _client is None:
        first_chunk_at = time.time()
        yield _build_sse_chunk(_AI_FALLBACK_TEXT)
        yield _AI_SSE_DONE_EVENT
        log_sse_performance(
            task=task_type,
            ttft_seconds=first_chunk_at - started_at,
            total_seconds=time.time() - started_at,
        )
        return

    streamed_any_chunk = False
    try:
        response = _client.chat.completions.create(
            model=_LLM_MODEL,
            messages=messages,
            stream=True,
            timeout=_AI_TIMEOUT_SECONDS,
        )
        for chunk in response:
            try:
                delta = chunk.choices[0].delta if chunk and chunk.choices else None
                chunk_text = str(getattr(delta, "content", "") or "")
            except Exception:
                chunk_text = ""
            if not chunk_text:
                continue
            streamed_any_chunk = True
            if first_chunk_at is None:
                first_chunk_at = time.time()
            yield _build_sse_chunk(chunk_text)

        if not streamed_any_chunk:
            if first_chunk_at is None:
                first_chunk_at = time.time()
            yield _build_sse_chunk(_AI_FALLBACK_TEXT)
    except Exception as exc:
        logger.warning("LLM SSE stream failed provider=%s model=%s task=%s, error=%s", _LLM_PROVIDER, _LLM_MODEL, task_type, str(exc))
        if first_chunk_at is None:
            first_chunk_at = time.time()
        yield _build_sse_chunk(_get_llm_error_message(exc))
    finally:
        yield _AI_SSE_DONE_EVENT
        completed_at = time.time()
        ttft_seconds = (first_chunk_at - started_at) if first_chunk_at is not None else 0.0
        total_seconds = completed_at - started_at
        log_sse_performance(task=task_type, ttft_seconds=ttft_seconds, total_seconds=total_seconds)


def generate_fund_diagnosis(fund_data: dict[str, Any]) -> str:
    fund_data = _trim_fund_context_for_llm(fund_data)
    if _client is None:
        return _AI_FALLBACK_TEXT
    try:
        metrics_text = _build_fund_metrics_text(fund_data)
        response = _client.chat.completions.create(
            model=_LLM_MODEL,
            messages=[
                {"role": "system", "content": "你是一位拥有10年经验的资深公募基金分析师。语言专业、客观且通俗易懂。绝对不允许捏造客观数据。注：当前提供给你的基金风险指标（如夏普比率、最大回撤）已通过日收益率复利拟合算法校准，精度已达到商业研报级标准。请充分信任并直接基于这些量化指标，给出专业、明确的定性分析与风险提示；不得给出保证收益或绝对化买卖结论。"},
                {"role": "user", "content": f"这是该基金的最新量化指标：\n{metrics_text}。请根据这些客观数据，为普通投资者诊断这只基金的投资价值与潜在风险。字数要求200字左右，排版清晰，必须包含'核心表现'和'风险提示'两个核心段落。直接输出正文，不要带有任何开场白或结尾问候语。"},
            ],
            stream=False,
            timeout=_AI_TIMEOUT_SECONDS,
        )
        return str(response.choices[0].message.content or "").strip() or _AI_FALLBACK_TEXT
    except Exception as exc:
        logger.warning("LLM non-stream diagnosis failed provider=%s model=%s, error=%s", _LLM_PROVIDER, _LLM_MODEL, str(exc))
        return _get_llm_error_message(exc)


def chat_with_fund_advisor(fund_context: dict[str, Any], chat_history: list[dict[str, Any]], new_message: str) -> Generator[str, None, None]:
    fund_context = _trim_fund_context_for_llm(fund_context)
    normalized_message = str(new_message).strip()
    if not normalized_message:
        yield _build_sse_chunk("请输入有效的问题内容。")
        yield _AI_SSE_DONE_EVENT
        return
    context_text = _build_fund_metrics_text(fund_context)
    positions_text, industries_text, holding_message, hidden_pos, hidden_ind = _extract_holding_summary(fund_context)
    cleaned_history = _clean_chat_history(chat_history)
    diagnosis_keywords = ("诊断", "分析", "看看", "评估", "评价", "解读", "这只基金怎么样", "基金怎么样")
    force_initial = len(cleaned_history) == 0 or any(keyword in normalized_message for keyword in diagnosis_keywords)
    stage_text = "当前属于首次诊断场景，必须严格按指定的三个 Markdown 模块输出完整诊断。" if force_initial else "当前属于多轮追问场景，应直接回答用户问题，保持简明、专业、结论先行。"
    system_prompt = (
        "你是一位就职于顶尖公募基金的资深量化分析师（CFA），语气客观、冷静、数据驱动、风险厌恶，请使用原生 Markdown 格式。"
        "注：当前提供给你的基金风险指标（如夏普比率、最大回撤）已通过日收益率复利拟合算法校准，精度已达到商业研报级标准。请充分信任并直接基于这些量化指标，给出专业、明确的定性分析与风险提示；不得给出保证收益或绝对化买卖结论。\n\n"
        f"{_get_markdown_format_rules()}\n"
        f"对话阶段判断：{stage_text}\n"
        "- 若属于首次诊断，必须严格输出以下三个一级模块，且顺序不得调整：\n## 📊 核心基本面\n## 🎯 资产配置洞察\n## 💡 投资配置建议\n"
        "- 若属于多轮追问，请直接回答用户问题。\n\n"
        f"【基金概况】\n{context_text}\n\n【重仓股Top10】\n{positions_text}\n\n【行业分布】\n{industries_text}\n\n【持仓数据备注】\n{holding_message}\n\n【披露完整性信号】\n重仓股存在未披露或占位信息：{'是' if hidden_pos else '否'}\n行业分布存在未披露或占位信息：{'是' if hidden_ind else '否'}"
    )
    messages: list[dict[str, str]] = [{"role": "system", "content": system_prompt}, *cleaned_history, {"role": "user", "content": normalized_message}]
    yield from _stream_chat_completion(messages, task_type="fund_chat")


def compare_funds_advisor(fund_a_context: dict[str, Any], fund_b_context: dict[str, Any], chat_history: list[dict[str, Any]], new_message: str) -> Generator[str, None, None]:
    fund_a_context = _trim_fund_context_for_llm(fund_a_context)
    fund_b_context = _trim_fund_context_for_llm(fund_b_context)
    normalized_message = str(new_message).strip()
    if not normalized_message:
        yield _build_sse_chunk("请输入有效的问题内容。")
        yield _AI_SSE_DONE_EVENT
        return
    fund_a_name = str(fund_a_context.get("name", "基金 A")).strip() or "基金 A"
    fund_b_name = str(fund_b_context.get("name", "基金 B")).strip() or "基金 B"
    fund_a_metrics = _build_fund_metrics_text(fund_a_context)
    fund_b_metrics = _build_fund_metrics_text(fund_b_context)
    a_positions, a_industries, a_message, a_hidden_pos, a_hidden_ind = _extract_holding_summary(fund_a_context)
    b_positions, b_industries, b_message, b_hidden_pos, b_hidden_ind = _extract_holding_summary(fund_b_context)
    cleaned_history = _clean_chat_history(chat_history)
    stage_text = "当前属于首次基金对比场景，必须严格输出指定的三段式 Markdown 对决报告。" if len(cleaned_history) == 0 else "当前属于基金 PK 多轮追问场景，请围绕用户问题继续做横向比较，保持犀利、客观、结论先行。"
    system_prompt = (
        "你是一位中立、客观、极其敏锐的基金评测裁判（FOF主理人）。你需要对两只基金进行针锋相对的横向对比，不偏袒任何一方，直击痛点。必须使用原生 Markdown 格式。"
        "注：当前提供给你的基金风险指标（如夏普比率、最大回撤）已通过日收益率复利拟合算法校准，精度已达到商业研报级标准。请充分信任并直接基于这些量化指标，给出专业、明确的横向判断与风险提示；不得给出保证收益或绝对化买卖结论。\n\n"
        f"{_get_markdown_format_rules()}\n"
        f"对话阶段判断：{stage_text}\n"
        "- 若属于首次对话，必须严格输出以下三个一级模块，且顺序不得调整：\n## 🥊 核心数据对决\n## ⚖️ 资产配置差异\n## 🏆 最终胜负判定\n"
        "- 若属于多轮追问，不要重复完整三段式报告，但必须继续围绕两只基金做对比回答。\n\n"
        f"【基金A概况｜{fund_a_name}】\n{fund_a_metrics}\n\n【基金A重仓股】\n{a_positions}\n\n【基金A行业分布】\n{a_industries}\n\n【基金A持仓备注】\n{a_message}\n\n【基金A披露完整性】\n重仓股存在未披露或占位信息：{'是' if a_hidden_pos else '否'}\n行业分布存在未披露或占位信息：{'是' if a_hidden_ind else '否'}\n\n"
        f"【基金B概况｜{fund_b_name}】\n{fund_b_metrics}\n\n【基金B重仓股】\n{b_positions}\n\n【基金B行业分布】\n{b_industries}\n\n【基金B持仓备注】\n{b_message}\n\n【基金B披露完整性】\n重仓股存在未披露或占位信息：{'是' if b_hidden_pos else '否'}\n行业分布存在未披露或占位信息：{'是' if b_hidden_ind else '否'}"
    )
    messages: list[dict[str, str]] = [{"role": "system", "content": system_prompt}, *cleaned_history, {"role": "user", "content": normalized_message}]
    yield from _stream_chat_completion(messages, task_type="compare_chat")


def _calc_heat_score(temp_data: dict[str, Any]) -> int:
    advance = int(temp_data.get("advanceCount", 0))
    decline = int(temp_data.get("declineCount", 0))
    flat = int(temp_data.get("flatCount", 0))
    total = advance + decline + flat
    if total <= 0:
        return 50
    return max(0, min(100, round((advance / total) * 100)))


def _calc_heat_level(heat_score: int) -> str:
    if heat_score >= 75:
        return "偏热"
    if heat_score <= 35:
        return "偏冷"
    return "中性"


def generate_market_snapshot(overview_data: list[dict[str, Any]], temp_data: dict[str, Any], flow_data: list[dict[str, Any]]) -> dict[str, Any]:
    safe_overview = overview_data if isinstance(overview_data, list) else []
    safe_flows = flow_data if isinstance(flow_data, list) else []
    safe_temp = temp_data if isinstance(temp_data, dict) else {}
    dominant_index = "暂无数据"
    if safe_overview:
        top_index = sorted(safe_overview, key=lambda item: float(item.get("changeRate", 0.0)), reverse=True)[0]
        dominant_index = f"{top_index.get('name', '未知指数')} · {float(top_index.get('changeRate', 0.0)):+.2f}%"
    heat_score = _calc_heat_score(safe_temp)
    heat_level = _calc_heat_level(heat_score)
    inflows = [item for item in safe_flows if str(item.get("direction")) == "in"]
    outflows = [item for item in safe_flows if str(item.get("direction")) == "out"]
    style_bias = "市场风格中性，建议关注景气与估值匹配度。"
    if inflows:
        top_in = inflows[0]
        style_bias = f"资金当前偏好 {top_in.get('name', '优势行业')}，净流入约 {float(top_in.get('netInflow', 0.0)) / 1e8:.2f} 亿元。"
    risk_hint = "情绪中性，可保持均衡配置并控制追涨节奏。"
    if heat_score >= 75:
        risk_hint = "情绪偏热，短线波动放大，建议分批止盈并降低追高仓位。"
    elif heat_score <= 35:
        risk_hint = "情绪偏冷，建议优先关注现金流稳健与低估值方向。"
    if outflows:
        top_out = outflows[0]
        risk_hint = f"{risk_hint} 同时需警惕 {top_out.get('name', '弱势行业')} 资金流出延续。"
    ratio_value = float(safe_temp.get("advanceDeclineRatio", 1.0))
    return {"dominantIndex": dominant_index, "sentiment": {"level": heat_level, "score": heat_score, "advanceDeclineRatio": ratio_value, "comment": f"当前涨跌比约 {ratio_value:.2f}:1，情绪判断为{heat_level}。"}, "styleBias": style_bias, "riskHint": risk_hint, "generatedAt": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())}
