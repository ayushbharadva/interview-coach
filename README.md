# Interview Coach

A mock interview that asks a question, grades your answer, and decides what to ask next.

I built it step by step to learn **LangGraph**. The steps are in [PLAN.md](PLAN.md).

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
    report -->|weak topics| agent[Agent finds study material]
```

## What it does

- It asks a question for each topic, waits for your answer, and three AI graders score it at the same time. You see each score as soon as it is ready.
- A weak answer gets up to two follow-up questions. A strong one moves on.
- At the end you get a report. For weak topics, a small LangChain agent searches the web for study material.
- You can close the page, or restart the server, and continue later.

![The report after a weak interview, with pages to read](screenshot.jpg)

## Try it for free

You need [uv](https://docs.astral.sh/uv/) and [Node.js](https://nodejs.org). This version needs no keys. It has a pretend AI that only counts the words of your answer.

```bash
uv run python -m lessons.step7_pretend_server
```

In a second terminal:

```bash
npm --prefix web install && npm --prefix web run dev
```

Then open http://127.0.0.1:3002.

## Use it with the real AI

Get free keys from [Groq](https://console.groq.com) (the AI) and [Tavily](https://tavily.com) (the web search). Copy `env.example` to `.env` and fill in the keys. Stop the pretend server, and start the real one:

```bash
uv run --env-file .env uvicorn app.api:api --port 8002
```

It also works without the page, in the terminal:

```bash
uv run --env-file .env python -m lessons.step5_restart monday RAG Python
```

`monday` is the name of your interview. To continue it later, run the same command with only the name.

Your answers are saved on your computer in `interviews.sqlite`. They are sent to Groq for grading, but not to the web search.

The topics are `Python`, `"LLM basics"`, `RAG` and `Agents`.

| Path | What is in it |
|---|---|
| `app/graph.py` | The interview: its state, nodes and edges |
| `app/grading.py` | The three graders |
| `app/follow_up.py` | Writes a follow-up question |
| `app/material.py` | The agent that finds study material |
| `app/questions.py` | The topics and the first questions |
| `app/api.py` | The API for the page. It sends every step live |
| `web/` | The page, in Next.js |
| `lessons/` | One small script per step, to run and play with |

## Why LangGraph?

- The code decides when to ask a follow-up and when to stop, not the AI.
- The interview waits for you, for a minute or for a day.
- A half-finished interview is not lost when the program restarts.

For a flow without waits and loops, LangChain alone is enough. I built that first: [company-researcher](https://github.com/ayushbharadva/company-researcher).
