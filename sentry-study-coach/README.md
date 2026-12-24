# StudyCoach — traced with Sentry Agent Tracing

A small Python agent replicating the core loop of my exam-prep study tool:
read a wrong question -> diagnose the cause -> 3 prescription questions ->
schedule spaced review (1/3/7 days). Built for the Sentry Agent Tracing
Challenge (DEV, entry period ends 2026-12-27 23:59 PST).

## Tracing

Manual `gen_ai.*` spans with sentry-sdk 3.x:

- `invoke_agent StudyCoach` (root, `gen_ai.invoke_agent`)
- `chat deepseek-chat` (`gen_ai.chat`, token usage attributes)
- `execute_tool schedule_review` (`gen_ai.execute_tool`)

## Model layer — disclosure

- With `DEEPSEEK_API_KEY` set: real DeepSeek API call, real token usage.
- Without it: deterministic local simulation; token counts are local
  estimates and latency is simulated to grow with prompt size. Local test
  numbers in `TESTLOG.md` are from the simulated mode and are labelled as
  such. Traces sent to Sentry for the challenge post must come from real
  runs against a real DSN; screenshot numbers replace local ones if they
  differ.

## Run

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python test_local.py          # mock transport, sends nothing
SENTRY_DSN=<dsn> .venv/bin/python study_coach.py v1
SENTRY_DSN=<dsn> .venv/bin/python study_coach.py v2
```

DSN and API key come only from environment variables. No secrets in code.

## v1 vs v2 (local, simulated model)

| run | input tokens (est.) | output tokens (est.) | latency (measured) | tool error |
|---|---:|---:|---:|---|
| v1 full history + misspelled tool | 1136 | 64 | 494.3 ms | KeyError `scheduel_review` |
| v2 summary + validated tool | 116 | 64 | 95.9 ms | none |

AI disclosure: AI tools assisted with code and copy under the author's
direction.
