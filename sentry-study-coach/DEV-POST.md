---
title: My exam coach burned tokens re-reading its own diary — Sentry traces showed me
published: false
tags: sentrychallenge, ai, python, observability
---

*This is a submission for the Sentry Agent Tracing Challenge.*

## What I built

I'm a big-data undergrad in Shaoyang, Hunan, preparing for China's
postgraduate entrance exam. My study-coach agent takes a question I got
wrong, diagnoses *why* (concept gap, calculation slip, misread, missing
method), generates three prescription questions on the same point, and
schedules spaced review at 1/3/7 days.

I traced it with Sentry Agent Tracing using manual `gen_ai.*` spans:
`invoke_agent StudyCoach` as the root, one `chat` span per model call
(with `gen_ai.usage.input_tokens` / `output_tokens`), and one
`execute_tool` span per tool call, grouped by conversation id.

Code: https://github.com/zhongkeliu001-ship-it/strive-deploy/tree/main/sentry-study-coach
Demo (the study tool this agent replicates):
https://zhongkeliu001-ship-it.github.io/strive-deploy/studybridge-code-for-humanity/

![Sentry Agents: 6 StudyCoach runs](SCREENSHOT_1)

## How it performs

Six real runs sent to Sentry (3 per version), as shown in the Agents
view: Agent Runs 6, Tool Calls 6, estimated cost $0.00136 total.

| run | total tokens (Sentry) | timespan (Sentry) | errors |
|---|---:|---:|---:|
| v1 (full history + misspelled tool) | 1.2K | 492 ms | 1 (KeyError) |
| v2 (summary + validated tool) | 180 | 95.5 ms | 0 |

![v1 trace: scheduel_review KeyError](SCREENSHOT_2)
![v2 trace: schedule_review, no error](SCREENSHOT_3)

## What went wrong

Two failure modes, seeded for demonstration and obvious in the traces:

1. **Context stuffing.** v1 pasted my entire mistake history into every
   diagnosis prompt. The `chat` span showed input tokens an order of
   magnitude larger than the actual question needed — the agent was
   re-reading its own diary on every run.
2. **A broken tool call.** The model-facing tool name was misspelled
   (`scheduel_review`), so the `execute_tool` span came back with
   `status=error` and `error.type=KeyError`. The run only completed
   because of a manual fallback.

## How I fixed it

- Send a one-line history summary instead of the full diary:
  input tokens 1136 -> 116 (**89.8% fewer**), Sentry timespan 492 ms -> 95.5 ms.
- Validate tool names against the registry before dispatch (closest-match
  repair): the error span disappears in v2.

## Bonus

Wasted tokens were the whole story here: the trace made the cost of
"just include everything, to be safe" impossible to ignore. Each run
carries a `gen_ai.conversation.id` so v1 and v2 can be compared side
by side in Sentry.

## Disclosure

AI tools assisted with code and this post, under my direction. The two
failure modes were seeded for demonstration. Plainly: the Sentry runs
used the deterministic local simulation of the model layer (no real
DeepSeek API call), so token counts are local estimates and latency is
measured wall clock of the simulated call. The traces, spans, tool
error and screenshots are real runs sent to Sentry.
