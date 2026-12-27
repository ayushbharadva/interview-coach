# Interview Coach

A mock interview that asks a question, grades your answer, and decides what to ask next.

I am building it step by step to learn **LangGraph**. The steps, and which are done, are in [PLAN.md](PLAN.md).

## How it works

```mermaid
flowchart TD
    pick[Pick a topic] --> ask[Ask a question]
    ask --> wait[Wait for your answer]
    wait --> a[Grade correctness] & b[Grade clarity] & c[Grade depth]
    a & b & c --> combine[Combine the scores]
    combine -->|weak| follow[Follow-up question] --> wait
    combine -->|strong| pick
    combine -->|all topics done| report[Final report]
```

## What works today

It picks a topic, asks a question, pauses, and continues with your answer. Then three AI graders score the answer at the same time. A weak answer gets up to two follow-up questions, a strong one moves on, and at the end you get a report. You can stop at any time and continue later, even after a restart. It runs in the terminal. Study material and a web page come next.

You need [uv](https://docs.astral.sh/uv/). The first part is free and needs no key:

```bash
uv sync
uv run python -m lessons.step2_wait RAG
```

For a whole interview, get a free key from [Groq](https://console.groq.com). Copy `env.example` to `.env`, fill in the key, and run:

```bash
uv run --env-file .env python -m lessons.step5_restart monday RAG Python
```

`monday` is the name of your interview. To continue it later, run the same command with only the name:

```bash
uv run --env-file .env python -m lessons.step5_restart monday
```

Your answers are saved on your computer in `interviews.sqlite`.

The topics are `Python`, `"LLM basics"`, `RAG` and `Agents`.

| Path | What is in it |
|---|---|
| `app/graph.py` | The interview: its state, nodes and edges |
| `app/grading.py` | The three graders |
| `app/follow_up.py` | Writes a follow-up question |
| `app/questions.py` | The topics and the first questions |
| `lessons/` | One small script per step, to run and play with |

## Why LangGraph?

- The code decides when to ask a follow-up and when to stop, not the AI.
- The interview waits for you, for a minute or for a day.
- A half-finished interview is not lost when the program restarts.

For a flow without waits and loops, LangChain alone is enough. I built that first: [company-researcher](https://github.com/ayushbharadva/company-researcher).
