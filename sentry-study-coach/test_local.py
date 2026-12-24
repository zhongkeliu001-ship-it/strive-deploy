"""Local test: mock transport captures spans, v1 vs v2 comparison.

Run: .venv/bin/python test_local.py
Writes TESTLOG.md with real measured numbers (tokens labelled estimates
when the model layer is simulated).
"""
from __future__ import annotations

import json
import pathlib

import sentry_sdk
from sentry_sdk.transport import Transport

import study_coach

HERE = pathlib.Path(__file__).parent


class MockTransport(Transport):
    def __init__(self):
        self.envelopes = []

    def capture_envelope(self, envelope):
        self.envelopes.append(envelope)

    def kill(self):
        pass


def extract_spans(transport: MockTransport) -> list[dict]:
    spans = []
    for envelope in transport.envelopes:
        for item in envelope.items:
            payload = item.payload.json if hasattr(item.payload, "json") else None
            if not payload:
                continue
            for span in payload.get("items", []) or payload.get("spans", []) or []:
                spans.append(span)
            # root transaction may carry contexts/attributes
            if payload.get("type") == "transaction" or "spans" in payload:
                spans.append(
                    {
                        "description": payload.get("transaction"),
                        "op": (payload.get("contexts", {}).get("trace", {}) or {}).get("op"),
                        "data": payload.get("data") or payload.get("attributes") or {},
                        "_root": True,
                    }
                )
    return spans


def main() -> None:
    transport = MockTransport()
    assert study_coach.init_sentry(transport=transport)
    results = {}
    for version in ("v1", "v2"):
        before = len(transport.envelopes)
        results[version] = study_coach.run(version)
        sentry_sdk.flush(timeout=5)
        results[version]["envelopes_sent"] = len(transport.envelopes) - before
    spans = extract_spans(transport)
    v1, v2 = results["v1"], results["v2"]
    token_note = (
        "estimated locally (simulated model, no DEEPSEEK_API_KEY)"
        if v1["simulated"]
        else "reported by DeepSeek API"
    )
    lines = [
        "# StudyCoach local test log",
        "",
        f"- sentry-sdk {sentry_sdk.VERSION}, mock transport, no DSN, nothing sent to Sentry",
        f"- model layer: {'SIMULATED (deterministic local)' if v1['simulated'] else 'real DeepSeek API'}",
        f"- token counts: {token_note}; latency: measured wall clock",
        "",
        "| run | input tokens | output tokens | latency ms | tool error | envelopes captured |",
        "|---|---:|---:|---:|---|---:|",
        f"| v1 (full history + misspelled tool) | {v1['input_tokens']} | {v1['output_tokens']} | {v1['latency_ms']} | {v1['tool_error']} | {v1['envelopes_sent']} |",
        f"| v2 (summary + validated tool) | {v2['input_tokens']} | {v2['output_tokens']} | {v2['latency_ms']} | {v2['tool_error']} | {v2['envelopes_sent']} |",
        "",
        f"- input token reduction: {v1['input_tokens']} -> {v2['input_tokens']} "
        f"({100 * (1 - v2['input_tokens'] / v1['input_tokens']):.1f}% fewer)",
        f"- latency change: {v1['latency_ms']}ms -> {v2['latency_ms']}ms",
        f"- captured span records: {len(spans)}",
        "",
        "## Captured spans (compact summary of mock-transport payloads)",
        "",
        "| span | sentry.op | status | key attributes |",
        "|---|---|---|---|",
        *[
            "| {name} | {op} | {status} | {attrs} |".format(
                name=s.get("name"),
                op=(s.get("attributes", {}).get("sentry.op", {}) or {}).get("value"),
                status=s.get("status"),
                attrs=", ".join(
                    f"{k}={v.get('value')}"
                    for k, v in (s.get("attributes") or {}).items()
                    if k.startswith("gen_ai.") or k in ("error.type", "study_coach.version")
                ),
            )
            for s in spans
        ],
        "",
        "## Run outputs",
        "",
        "```json",
        json.dumps(results, indent=2, ensure_ascii=False),
        "```",
    ]
    (HERE / "TESTLOG.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines[:16]))
    assert v1["tool_error"] and not v2["tool_error"]
    assert v2["input_tokens"] < v1["input_tokens"]
    assert transport.envelopes, "mock transport captured nothing"
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
