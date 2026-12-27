"""Step 2: the graph waits for you. New ideas: interrupt, and Command(resume=...) to continue.

It uses no AI, so it is free and needs no key.
Run: uv run python -m lessons.step2_wait RAG
"""

import sys

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

from app.graph import builder, interview_settings
from app.questions import QUESTIONS

interview_graph = builder.compile(checkpointer=InMemorySaver())  # lessons 1 to 4 save nothing

topics = sys.argv[1:] or ["RAG"]
unknown = [topic for topic in topics if topic not in QUESTIONS]
if unknown:
    sys.exit(f"Unknown topic: {', '.join(unknown)}. Choose from: {', '.join(QUESTIONS)}")

settings = interview_settings("my-interview")

# 1. Run until the pause. invoke comes back, although the graph is not finished
paused = interview_graph.invoke({"topics_left": topics}, settings)
print("Question:", paused["__interrupt__"][0].value)

# 2. Nothing runs now. The state is saved, and LangGraph knows where to continue
print("(paused inside:", interview_graph.get_state(settings).next[0] + ")")

answer = ""
while not answer:
    answer = input("\nYour answer: ").strip()

# 3. Continue the same interview. The answer becomes the result of interrupt()
# interrupt_after stops before the graders of step 3, so this lesson stays free
finished = interview_graph.invoke(
    Command(resume=answer), settings, interrupt_after=["wait_for_answer"]
)
print("\nSaved in the state:")
for name, value in finished.items():
    print(f"  {name}: {value}")
