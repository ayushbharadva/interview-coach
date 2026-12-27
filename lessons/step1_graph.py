"""Step 1: the smallest graph. New ideas: state, nodes and edges.

It uses no AI, so it is free and needs no key.
Run: uv run python -m lessons.step1_graph RAG Python
"""

import sys

from app.graph import interview_graph
from app.questions import QUESTIONS

topics = sys.argv[1:] or ["RAG", "Python"]
unknown = [topic for topic in topics if topic not in QUESTIONS]
if unknown:
    sys.exit(f"Unknown topic: {', '.join(unknown)}. Choose from: {', '.join(QUESTIONS)}")

state = {"topics_left": topics}
print("Start:     ", state)

# stream runs the graph and shows what each node changed. invoke would give only the end state
for update in interview_graph.stream(state, stream_mode="updates"):
    for node, changes in update.items():
        print(f"{node + ':':<11}", changes)

print("\nThe edges:")
for edge in interview_graph.get_graph().edges:
    print(f"  {edge.source} → {edge.target}")
