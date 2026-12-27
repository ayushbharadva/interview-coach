# Interview Coach: plan

A mock interview that asks, grades your answer, and decides what to ask next.

**Goal:** understand LangGraph. Small, but complete and with a UI.
The LangChain part is a separate project: [company-researcher](https://github.com/ayushbharadva/company-researcher).

## How it works

```
pick topic → ask → wait for your answer
                      ├→ grade correctness ─┐
                      ├→ grade clarity ─────┼→ combine scores
                      └→ grade depth ───────┘        │
              weak: follow-up question ←─────────────┤
              strong: next topic ←───────────────────┤
              all topics done: final report ←────────┘
                        ↓ weak topics
              agent finds study material
```

**Why LangGraph:** the code must control the follow-up limit, the grading and when the interview ends. A half-finished interview must not be lost.

**Why a fixed list for the first questions:** it is free and always correct. The AI grades the answers and writes the follow-ups, because those depend on what you said.

## What is on the screen

- Choose the topics, for example "RAG" and "Python"
- The question, and a box for your answer
- Scores for correctness, clarity and depth, with one tip
- A progress bar, and a final report with your weak topics and pages to read

## Steps

One new idea per step. For each: explain it → write it → run it → tick it.

- [x] **0. Setup:** public repo, packages, rules
- [x] **1. Smallest graph:** pick topic → ask. *Learn: state, nodes, edges*
- [x] **2. Wait for you:** pause, then continue with your answer. *Learn: `interrupt`, checkpointer*
- [x] **3. Grade:** three graders at the same time. *Learn: parallel nodes, reducers*
- [x] **4. Decide:** follow-up, next topic or finish. *Learn: conditional edges, loops with a limit*
- [x] **5. Survive a restart:** stop the server and continue. *Learn: saving state in SQLite*
- [x] **6. Combine:** one node is a LangChain agent that finds study material for weak topics. *Learn: LangChain inside LangGraph*
- [x] **7. UI:** FastAPI and Next.js. *Learn: showing graph progress live*

## Later, not now

Login, voice answers, history across interviews, going live.
