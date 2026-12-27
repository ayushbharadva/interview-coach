# Interview Coach

A mock interview that asks a question, grades your answer, and decides what to ask next.

I am building it step by step to learn **LangGraph**. The steps, and which are done, are in [PLAN.md](PLAN.md).

## How it will work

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

## Why LangGraph?

- The code decides when to ask a follow-up and when to stop, not the AI.
- The interview waits for you, for a minute or for a day.
- A half-finished interview is not lost when the program restarts.

For a flow without waits and loops, LangChain alone is enough. I built that first: [company-researcher](https://github.com/ayushbharadva/company-researcher).
