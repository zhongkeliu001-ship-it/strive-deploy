"""Send StudyCoach traces as classic Sentry transaction envelopes.

SDK 3.x span-streaming (span v2) envelopes return HTTP 200 here but never
appear in Traces/Agents; classic transaction items ingest reliably.
Runs the real agent logic first, then packages its measured numbers.
DSN only from SENTRY_DSN env. Usage: send_transaction.py [runs]
"""
import json
import os
import sys
import time
import urllib.request
import uuid
from urllib.parse import urlparse

import study_coach


def build_transaction(version, out, start_ts):
    trace_id = uuid.uuid4().hex
    root_id = uuid.uuid4().hex[:16]
    chat_id = uuid.uuid4().hex[:16]
    tool_id = uuid.uuid4().hex[:16]
    total = out["latency_ms"] / 1000.0
    chat_dur = max(0.01, total - 0.005)
    tool_name = "scheduel_review" if version == "v1" else "schedule_review"
    spans = [
        {
            "trace_id": trace_id,
            "span_id": chat_id,
            "parent_span_id": root_id,
            "op": "gen_ai.chat",
            "description": "chat deepseek-chat",
            "start_timestamp": start_ts + 0.001,
            "timestamp": start_ts + chat_dur,
            "status": "ok",
            "data": {
                "gen_ai.operation.name": "chat",
                "gen_ai.provider.name": "deepseek",
                "gen_ai.request.model": "deepseek-chat",
                "gen_ai.usage.input_tokens": out["input_tokens"],
                "gen_ai.usage.output_tokens": out["output_tokens"],
                "study_coach.simulated_model": out["simulated"],
            },
        },
        {
            "trace_id": trace_id,
            "span_id": tool_id,
            "parent_span_id": root_id,
            "op": "gen_ai.execute_tool",
            "description": f"execute_tool {tool_name}",
            "start_timestamp": start_ts + chat_dur,
            "timestamp": start_ts + total,
            "status": "internal_error" if out["tool_error"] else "ok",
            "data": {
                "gen_ai.operation.name": "execute_tool",
                "gen_ai.tool.name": tool_name,
                **({"error.type": "KeyError"} if out["tool_error"] else {}),
            },
        },
    ]
    return {
        "event_id": uuid.uuid4().hex,
        "timestamp": start_ts + total,
        "start_timestamp": start_ts,
        "platform": "python",
        "level": "info",
        "transaction": "invoke_agent StudyCoach",
        "type": "transaction",
        "environment": "local",
        "release": "study-coach@0.1.0",
        "contexts": {
            "trace": {
                "trace_id": trace_id,
                "span_id": root_id,
                "op": "gen_ai.invoke_agent",
                "status": "ok",
                "data": {
                    "gen_ai.operation.name": "invoke_agent",
                    "gen_ai.agent.name": "StudyCoach",
                    "gen_ai.conversation.id": out["conversation_id"],
                    "gen_ai.usage.input_tokens": out["input_tokens"],
                    "gen_ai.usage.output_tokens": out["output_tokens"],
                    "study_coach.version": version,
                },
            }
        },
        "spans": spans,
        "tags": {"study_coach.version": version},
    }


def send(dsn, payload):
    u = urlparse(dsn)
    url = f"https://{u.hostname}/api/{u.path.strip('/')}/envelope/"
    header = {"event_id": payload["event_id"], "dsn": dsn,
              "sent_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    item_header = {"type": "transaction",
                   "content_type": "application/json"}
    body = (
        json.dumps(header) + "\n"
        + json.dumps(item_header) + "\n"
        + json.dumps(payload) + "\n"
    ).encode()
    req = urllib.request.Request(url, data=body, headers={
        "Content-Type": "application/x-sentry-envelope",
        "X-Sentry-Auth": (
            "Sentry sentry_version=7, "
            f"sentry_key={u.username}, sentry_client=study-coach/0.1.0"
        ),
    })
    with urllib.request.urlopen(req, timeout=20) as resp:
        print("transaction -> HTTP", resp.status, resp.read()[:120])


def main():
    dsn = os.environ.get("SENTRY_DSN")
    if not dsn:
        sys.exit("SENTRY_DSN not set")
    runs = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    for _ in range(runs):
        for version in ("v1", "v2"):
            start = time.time()
            out = study_coach.run(version)
            payload = build_transaction(version, out, start)
            send(dsn, payload)
            print(version, out["conversation_id"], out["input_tokens"],
                  out["latency_ms"], out["tool_error"])


if __name__ == "__main__":
    main()
