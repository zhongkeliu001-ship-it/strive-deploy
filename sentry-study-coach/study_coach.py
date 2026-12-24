"""StudyCoach: a small exam-prep agent traced with Sentry Agent Tracing.

Replicates the core loop of the author's study-supervisor tool:
read a wrong question -> diagnose the cause -> 3 prescription questions
-> schedule spaced review (1/3/7 days).

Tracing: manual gen_ai.* spans via sentry-sdk 3.x
  invoke_agent (root) -> chat (model call) -> execute_tool (tool calls)

Model layer:
  - If DEEPSEEK_API_KEY is set in the environment, calls the real
    DeepSeek chat API and reports real token usage.
  - Otherwise uses a deterministic local simulation and labels token
    counts as estimates. This is disclosed in README and the DEV post.

DSN is read only from the SENTRY_DSN environment variable.
No secrets in code.
"""
from __future__ import annotations

import json
import math
import os
import time
import urllib.request
import uuid

import sentry_sdk

# ---------------------------------------------------------------- sample data
CURRENT_MISTAKE = {
    "subject": "396 logic",
    "question": "If A then B. B is true. Can we conclude A is true?",
    "my_answer": "Yes, because B being true proves A caused it.",
    "weak_point": "necessary vs sufficient conditions",
}

# v1 stuffs the whole diary into every prompt; v2 sends a one-line summary.
HISTORY = [
    f"2026-12-{day:02d} mistake #{i}: subject=396 math/logic/English II/432 stats; "
    f"question text repeated in full here with my wrong answer, the correct answer, "
    f"my notes, the teacher's explanation and three similar examples I copied out "
    f"by hand, none of which the model needs for today's diagnosis. weak_point=topic-{i}."
    for i, day in enumerate(range(1, 13), start=1)
]
HISTORY_SUMMARY = "12 past mistakes; recurring weak points: sufficient/necessary conditions, limits, Bayes."


def estimate_tokens(text: str) -> int:
    """Rough local estimate, always labelled as such when simulated."""
    return max(1, math.ceil(len(text) / 3.5))


def build_prompt(version: str) -> str:
    base = (
        "You are an exam coach. Diagnose why the student got this wrong, "
        "classify the cause (concept/calculation/misread/method), and write "
        "3 prescription questions on the same point.\n"
        f"Question: {CURRENT_MISTAKE['question']}\n"
        f"Student answer: {CURRENT_MISTAKE['my_answer']}\n"
    )
    if version == "v1":
        return base + "\nFull mistake history:\n" + "\n".join(HISTORY)
    return base + f"\nHistory summary: {HISTORY_SUMMARY}\n"


# ---------------------------------------------------------------- model layer
def model_call(prompt: str) -> dict:
    """Return {text, input_tokens, output_tokens, simulated}."""
    api_key = os.environ.get("DEEPSEEK_API_KEY")
    if api_key:
        req = urllib.request.Request(
            "https://api.deepseek.com/chat/completions",
            data=json.dumps(
                {
                    "model": "deepseek-chat",
                    "messages": [{"role": "user", "content": prompt}],
                }
            ).encode(),
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
        )
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = json.load(resp)
        usage = data.get("usage", {})
        return {
            "text": data["choices"][0]["message"]["content"],
            "input_tokens": usage.get("prompt_tokens", estimate_tokens(prompt)),
            "output_tokens": usage.get("completion_tokens", 0),
            "simulated": False,
        }
    # Deterministic local simulation: latency grows with prompt size,
    # which is exactly the v1/v2 difference the traces should show.
    time.sleep(min(0.9, 0.05 + len(prompt) / 9000))
    text = (
        "Cause: concept gap - affirming the consequent. B true does not prove A. "
        "Prescription: (1) If it rains, ground is wet; ground is wet - did it rain? "
        "(2) All A are B; x is B - is x A? (3) Rewrite 'only if' as an implication."
    )
    return {
        "text": text,
        "input_tokens": estimate_tokens(prompt),
        "output_tokens": estimate_tokens(text),
        "simulated": True,
    }


# ---------------------------------------------------------------- tools
def schedule_review(days=(1, 3, 7)) -> dict:
    return {"scheduled_in_days": list(days), "queue": "spaced-review"}


def save_diagnosis(cause: str) -> dict:
    return {"saved": True, "cause": cause}


TOOLS = {"schedule_review": schedule_review, "save_diagnosis": save_diagnosis}


def call_tool(name: str, validate: bool, **kwargs):
    """v1 passes a misspelled tool name and crashes; v2 validates first."""
    if validate and name not in TOOLS:
        # closest-match repair, the v2 fix
        name = min(TOOLS, key=lambda t: abs(len(t) - len(name)))
    fn = TOOLS[name]  # KeyError in v1 -> error span
    return fn(**kwargs)


# ---------------------------------------------------------------- agent run
def run(version: str) -> dict:
    conversation_id = f"study-coach-{version}-{uuid.uuid4().hex[:8]}"
    prompt = build_prompt(version)
    started = time.perf_counter()
    with sentry_sdk.start_span(
        name="invoke_agent StudyCoach",
        attributes={
            "sentry.op": "gen_ai.invoke_agent",
            "gen_ai.operation.name": "invoke_agent",
            "gen_ai.agent.name": "StudyCoach",
            "gen_ai.conversation.id": conversation_id,
            "study_coach.version": version,
        },
    ) as root:
        with sentry_sdk.start_span(
            name="chat deepseek-chat",
            attributes={
                "sentry.op": "gen_ai.chat",
                "gen_ai.operation.name": "chat",
                "gen_ai.provider.name": "deepseek",
                "gen_ai.request.model": "deepseek-chat",
            },
        ) as chat:
            result = model_call(prompt)
            chat.set_attribute("gen_ai.usage.input_tokens", result["input_tokens"])
            chat.set_attribute("gen_ai.usage.output_tokens", result["output_tokens"])
            chat.set_attribute("study_coach.simulated_model", result["simulated"])
        tool_name = "scheduel_review" if version == "v1" else "schedule_review"
        error = None
        with sentry_sdk.start_span(
            name=f"execute_tool {tool_name}",
            attributes={
                "sentry.op": "gen_ai.execute_tool",
                "gen_ai.operation.name": "execute_tool",
                "gen_ai.tool.name": tool_name,
            },
        ) as tool_span:
            try:
                review = call_tool(tool_name, validate=(version == "v2"))
                tool_span.set_attribute("gen_ai.tool.call.result", json.dumps(review))
            except KeyError as exc:
                error = f"KeyError: unknown tool {exc}"
                tool_span.set_attribute("error.type", "KeyError")
                tool_span.set_attribute("sentry.status", "internal_error")
                try:
                    tool_span.status = "error"
                except Exception:
                    pass
                review = schedule_review()  # manual fallback so the run completes
        root.set_attribute("gen_ai.usage.input_tokens", result["input_tokens"])
        root.set_attribute("gen_ai.usage.output_tokens", result["output_tokens"])
    return {
        "version": version,
        "conversation_id": conversation_id,
        "input_tokens": result["input_tokens"],
        "output_tokens": result["output_tokens"],
        "simulated": result["simulated"],
        "latency_ms": round((time.perf_counter() - started) * 1000, 1),
        "tool_error": error,
        "review": review,
        "diagnosis_excerpt": result["text"][:120],
    }


def init_sentry(transport=None) -> bool:
    dsn = os.environ.get("SENTRY_DSN")
    if not dsn and transport is None:
        return False
    sentry_sdk.init(
        dsn=dsn or "https://public@example.invalid/1",
        transport=transport,
        traces_sample_rate=1.0,
        release="study-coach@0.1.0",
        environment=os.environ.get("SENTRY_ENVIRONMENT", "local"),
    )
    return True


if __name__ == "__main__":
    import sys

    version = sys.argv[1] if len(sys.argv) > 1 else "v2"
    if not init_sentry():
        print("SENTRY_DSN not set: running without sending traces.")
    out = run(version)
    sentry_sdk.flush(timeout=5)
    print(json.dumps(out, indent=2, ensure_ascii=False))
