"""Step 4: a whole interview. New ideas: conditional edges, and a loop with a limit.

It needs a Groq key. Each answer uses 3 requests, and each follow-up question 1 more.
Run: uv run --env-file .env python -m lessons.step4_decide RAG Python
"""

import sys

from langgraph.checkpoint.memory import InMemorySaver

from app.graph import builder, interview_settings
from lessons.terminal import check_topics, play

topics = check_topics(sys.argv[1:] or ["RAG", "Python"])
graph = builder.compile(checkpointer=InMemorySaver())  # lost when the program stops: see step 5
play(graph, interview_settings("my-interview"), {"topics_left": topics})
