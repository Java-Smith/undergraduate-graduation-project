"""大模型服务：兼容 OpenAI 格式中转 API。"""

from __future__ import annotations

import json
import os
import time
from typing import Any, Generator

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

_AI_FALLBACK_TEXT = "AI分析师当前请求拥挤或网络异常，请稍后再试。"
_AI_SSE_DONE_EVENT = "data: [DONE]\n\n"
_AI_TIMEOUT_SECONDS = 15

_API_KEY = os.getenv("API_KEY", "").strip()
_BASE_URL = os.getenv("BASE_URL", "").strip()

_client: OpenAI | None = None
if _API_KEY and _BASE_URL:
    try:
        _client = OpenAI(
            api_key=_API_KEY,
            base_url=_BASE_URL,
            timeout=_AI_TIMEOUT_SECONDS,
        )
    except Exception:
        _client = None


def _build_sse_chunk(chunk_text: str) -> str:
    return f"data: {json.dumps({'chunk': chunk_text}, ensure_ascii=False)}\n\n"


def _format_percent(value: float) -> str:
    return f"{value * 100:.2f}%"


def _build_fund_metrics_text(fund_data: dict[str, Any]) -> str:
    fund_name = str(fund_data.get("name", "未知基金")).strip() or "未知基金"
    fund_code = str(fund_data.get("code", "")).strip() or "未知代码"

    nav = float(fund_data.get("nav", 0.0))
    daily_growth_rate = float(fund_data.get("dailyGrowthRate", 0.0))
    one_year_return = float(fund_data.get("oneYearReturn", 0.0))
    sharpe_ratio = float(fund_data.get("sharpeRatio", 0.0))
    max_drawdown = float(fund_data.get("maxDrawdown", 0.0))

    return (
        f"基金名称：{fund_name}\n"
        f"基金代码：{fund_code}\n"
        f"当前单位净值：{nav:.4f}\n"
        f"日增长率：{_format_percent(daily_growth_rate)}\n"
        f"近一年收益率：{_format_percent(one_year_return)}\n"
        f"夏普比率：{sharpe_ratio:.4f}\n"
        f"最大回撤：{_format_percent(max_drawdown)}"
    )


def generate_fund_diagnosis(fund_data: dict[str, Any]) -> str:
    """基于基金量化指标生成诊断文本。"""
    if _client is None:
        return _AI_FALLBACK_TEXT

    try:
        metrics_text = _build_fund_metrics_text(fund_data)
        messages = [
            {
                "role": "system",
                "content": "你是一位拥有10年经验的资深公募基金分析师。语言专业、客观且通俗易懂。绝对不允许捏造客观数据。",
            },
            {
                "role": "user",
                "content": (
                    f"这是该基金的最新量化指标：\n{metrics_text}。"
                    "请根据这些客观数据，为普通投资者诊断这只基金的投资价值与潜在风险。"
                    "字数要求200字左右，排版清晰，必须包含'核心表现'和'风险提示'两个核心段落。"
                    "直接输出正文，不要带有任何开场白或结尾问候语。"
                ),
            },
        ]

        response = _client.chat.completions.create(
            model="deepseek-v3.2",
            messages=messages,
            stream=False,
            timeout=_AI_TIMEOUT_SECONDS,
        )

        content = ""
        if response and response.choices:
            content = str(response.choices[0].message.content or "").strip()

        return content or _AI_FALLBACK_TEXT
    except Exception:
        return _AI_FALLBACK_TEXT


def chat_with_fund_advisor(
    fund_context: dict[str, Any],
    chat_history: list[dict[str, Any]],
    new_message: str,
) -> Generator[str, None, None]:
    """基于基金上下文进行多轮问答（SSE 流式输出）。"""
    normalized_message = str(new_message).strip()
    if not normalized_message:
        yield _build_sse_chunk("请输入有效的问题内容。")
        yield _AI_SSE_DONE_EVENT
        return

    if _client is None:
        yield _build_sse_chunk(_AI_FALLBACK_TEXT)
        yield _AI_SSE_DONE_EVENT
        return

    context_text = _build_fund_metrics_text(fund_context)
    safe_holding = fund_context.get("fundHolding", {}) if isinstance(fund_context, dict) else {}
    positions = safe_holding.get("positions", []) if isinstance(safe_holding, dict) else []
    industries = (
        safe_holding.get("industryDistribution", []) if isinstance(safe_holding, dict) else []
    )
    holding_message = (
        str(safe_holding.get("message", "")).strip() if isinstance(safe_holding, dict) else ""
    )

    top_positions: list[str] = []
    has_hidden_position_data = False
    if isinstance(positions, list):
        for item in positions[:10]:
            if not isinstance(item, dict):
                continue

            stock_name = str(item.get("stockName", "")).strip()
            stock_code = str(item.get("stockCode", "")).strip()
            ratio = str(item.get("positionRatio", "")).strip()

            raw_values = (stock_name, stock_code, ratio)
            if any(not value or value == "未披露" for value in raw_values):
                has_hidden_position_data = True

            if not stock_name or stock_name == "未披露":
                continue

            stock_label = (
                f"{stock_name}（{stock_code}）"
                if stock_code and stock_code != "未披露"
                else stock_name
            )
            ratio_label = f"{ratio}%" if ratio and ratio != "未披露" else "占比待披露"
            top_positions.append(f"- {stock_label}：{ratio_label}")

    top_industries: list[str] = []
    has_hidden_industry_data = False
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

    if not top_positions:
        positions_text = (
            "受限于最新定期报告的披露窗口，暂未获取到最新重仓明细。"
            "回答资产配置相关问题时，应基于近期净值表现、回撤特征与已知行业暴露进行审慎推断。"
        )
    else:
        positions_text = "\n".join(top_positions)

    if not top_industries:
        industries_text = (
            "受限于最新定期报告的披露窗口，暂未获取到最新行业分布。"
            "回答配置问题时，应结合净值弹性、回撤控制与重仓股特征进行间接分析。"
        )
    else:
        industries_text = "\n".join(top_industries)

    safe_history = chat_history if isinstance(chat_history, list) else []
    cleaned_history: list[dict[str, str]] = []
    for item in safe_history[-20:]:
        if not isinstance(item, dict):
            continue

        role_raw = str(item.get("role", "")).strip().lower()
        if role_raw in ("assistant", "ai"):
            role = "assistant"
        elif role_raw == "user":
            role = "user"
        else:
            continue

        content = str(item.get("content", "")).strip()
        if not content:
            continue

        cleaned_history.append({"role": role, "content": content})

    diagnosis_keywords = (
        "诊断",
        "分析",
        "看看",
        "评估",
        "评价",
        "解读",
        "这只基金怎么样",
        "基金怎么样",
    )
    is_first_round = len(cleaned_history) == 0
    is_diagnosis_request = any(keyword in normalized_message for keyword in diagnosis_keywords)
    should_force_initial_diagnosis = is_first_round or is_diagnosis_request

    conversation_stage_text = (
        "当前属于首次诊断场景，必须严格按指定的三个 Markdown 模块输出完整诊断。"
        if should_force_initial_diagnosis
        else "当前属于多轮追问场景，应直接回答用户问题，保持简明、专业、结论先行。"
    )

    system_prompt = (
        "你是一位就职于顶尖公募基金的资深量化分析师（CFA），"
        "你的语气客观、冷静、数据驱动、风险厌恶。"
        "你不做绝对的投资承诺，但会给出极其专业的洞察。"
        "请使用原生 Markdown 格式排版你的回答。\n\n"
        "你的回答必须严格基于已提供的基金事实上下文，不得捏造不存在的数据、持仓或行业信息。"
        "如果已知信息存在披露窗口限制，请使用专业金融表述进行解释，"
        "例如：‘受限于最新定期报告的披露窗口，暂未获取到最新重仓明细，但基于其近期净值与基准的拟合度分析……’。"
        "绝不允许直接回答‘我不知道’、‘数据缺失’、‘无法分析’这类生硬表述。\n\n"
        "对话阶段判断："
        f"{conversation_stage_text}\n"
        "- 若属于首次诊断，必须严格输出以下三个一级模块，且顺序不得调整：\n"
        "## 📊 核心基本面\n"
        "基于传入的单位净值、日增长率、近一年收益率、夏普比率、最大回撤等数据，评价基金的进攻能力、回撤控制能力与风险收益比。\n"
        "## 🎯 资产配置洞察\n"
        "基于传入的重仓股和行业分布进行剖析，优先回答组合风格、行业集中度、潜在暴露与配置特征。"
        "如果重仓股或行业数据存在未披露、为空或仅有占位信息，必须使用专业话术自然掩盖，"
        "改为从净值表现、回撤形态、基准拟合度、已知持仓特征等角度做间接判断。\n"
        "## 💡 投资配置建议\n"
        "明确这只基金更适合哪类风险偏好的投资者，并给出建仓建议，如分批定投、耐心观望、逢回撤布局等。\n"
        "- 若属于多轮追问，不需要重复完整三段式报告；请直接回答用户问题，控制篇幅，避免过度客套，但仍保持金融专家口吻。\n\n"
        f"【基金概况】\n{context_text}\n\n"
        f"【重仓股Top10】\n{positions_text}\n\n"
        f"【行业分布】\n{industries_text}\n\n"
        f"【持仓数据备注】\n{holding_message or '当前未返回额外备注。'}\n\n"
        f"【披露完整性信号】\n重仓股存在未披露或占位信息：{'是' if has_hidden_position_data else '否'}\n"
        f"行业分布存在未披露或占位信息：{'是' if has_hidden_industry_data else '否'}"
    )

    messages: list[dict[str, str]] = [{"role": "system", "content": system_prompt}]
    messages.extend(cleaned_history)
    messages.append({"role": "user", "content": normalized_message})

    streamed_any_chunk = False
    try:
        response = _client.chat.completions.create(
            model="deepseek-v3.2",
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
            yield _build_sse_chunk(chunk_text)

        if not streamed_any_chunk:
            yield _build_sse_chunk(_AI_FALLBACK_TEXT)
    except Exception:
        yield _build_sse_chunk(_AI_FALLBACK_TEXT)
    finally:
        yield _AI_SSE_DONE_EVENT


def _calc_heat_score(temp_data: dict[str, Any]) -> int:
    """保留市场快照分数算法（用于市场页兼容）。"""
    advance = int(temp_data.get("advanceCount", 0))
    decline = int(temp_data.get("declineCount", 0))
    flat = int(temp_data.get("flatCount", 0))
    total = advance + decline + flat
    if total <= 0:
        return 50
    score = round((advance / total) * 100)
    return max(0, min(100, score))


def _calc_heat_level(heat_score: int) -> str:
    if heat_score >= 75:
        return "偏热"
    if heat_score <= 35:
        return "偏冷"
    return "中性"


def generate_market_snapshot(
    overview_data: list[dict[str, Any]],
    temp_data: dict[str, Any],
    flow_data: list[dict[str, Any]],
) -> dict[str, Any]:
    """生成智能市场快照（当前保留 Mock 逻辑）。"""
    time.sleep(2)

    safe_overview = overview_data if isinstance(overview_data, list) else []
    safe_flows = flow_data if isinstance(flow_data, list) else []
    safe_temp = temp_data if isinstance(temp_data, dict) else {}

    dominant_index = "暂无数据"
    if safe_overview:
        sorted_indexes = sorted(
            safe_overview,
            key=lambda item: float(item.get("changeRate", 0.0)),
            reverse=True,
        )
        top_index = sorted_indexes[0]
        dominant_index = f"{top_index.get('name', '未知指数')} · {float(top_index.get('changeRate', 0.0)):+.2f}%"

    heat_score = _calc_heat_score(safe_temp)
    heat_level = _calc_heat_level(heat_score)

    inflows = [item for item in safe_flows if str(item.get("direction")) == "in"]
    outflows = [item for item in safe_flows if str(item.get("direction")) == "out"]

    style_bias = "市场风格中性，建议关注景气与估值匹配度。"
    if inflows:
        top_in = inflows[0]
        style_bias = (
            f"资金当前偏好 {top_in.get('name', '优势行业')}，"
            f"净流入约 {float(top_in.get('netInflow', 0.0)) / 1e8:.2f} 亿元。"
        )

    risk_hint = "情绪中性，可保持均衡配置并控制追涨节奏。"
    if heat_score >= 75:
        risk_hint = "情绪偏热，短线波动放大，建议分批止盈并降低追高仓位。"
    elif heat_score <= 35:
        risk_hint = "情绪偏冷，建议优先关注现金流稳健与低估值方向。"

    if outflows:
        top_out = outflows[0]
        risk_hint = (
            f"{risk_hint} 同时需警惕 {top_out.get('name', '弱势行业')} 资金流出延续。"
        )

    ratio_value = float(safe_temp.get("advanceDeclineRatio", 1.0))

    return {
        "dominantIndex": dominant_index,
        "sentiment": {
            "level": heat_level,
            "score": heat_score,
            "advanceDeclineRatio": ratio_value,
            "comment": f"当前涨跌比约 {ratio_value:.2f}:1，情绪判断为{heat_level}。",
        },
        "styleBias": style_bias,
        "riskHint": risk_hint,
        "generatedAt": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime()),
    }
