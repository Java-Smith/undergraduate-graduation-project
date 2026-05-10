from pathlib import Path

path = Path("backend/services/llm_service.py")
content = path.read_text(encoding="utf-8")

start = content.find("\ndef _build_fund_local_fallback")
end = content.find("\ndef _extract_holding_summary", start)
if start != -1 and end != -1:
    content = content[:start] + "\n" + content[end:]

content = content.replace(
    "def _stream_chat_completion(messages: list[dict[str, str]], task_type: str, fallback_text: str = _AI_FALLBACK_TEXT) -> Generator[str, None, None]:",
    "def _stream_chat_completion(messages: list[dict[str, str]], task_type: str) -> Generator[str, None, None]:",
)
content = content.replace("yield _build_sse_chunk(fallback_text)", "yield _build_sse_chunk(_AI_FALLBACK_TEXT)")
content = content.replace(
    "yield from _stream_chat_completion(messages, task_type=\"fund_chat\", fallback_text=_build_fund_local_fallback(fund_context))",
    "yield from _stream_chat_completion(messages, task_type=\"fund_chat\")",
)
content = content.replace(
    "yield from _stream_chat_completion(messages, task_type=\"compare_chat\", fallback_text=_build_compare_local_fallback(fund_a_context, fund_b_context))",
    "yield from _stream_chat_completion(messages, task_type=\"compare_chat\")",
)

path.write_text(content, encoding="utf-8")
print("local fallback removed")
