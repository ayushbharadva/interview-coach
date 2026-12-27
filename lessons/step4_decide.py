"""Step 4: a whole interview. New ideas: conditional edges, and a loop with a limit.

It needs a Groq key. Each answer uses 3 requests, and each follow-up question 1 more.
Run: uv run --env-file .env python -m lessons.step4_decide RAG Python
"""

import sys

import groq
from langgraph.types import Command

from app.graph import GOOD_SCORE, interview_graph, interview_settings
from app.questions import QUESTIONS

topics = sys.argv[1:] or ["RAG", "Python"]
unknown = [topic for topic in topics if topic not in QUESTIONS]
if unknown:
    sys.exit(f"Unknown topic: {', '.join(unknown)}. Choose from: {', '.join(QUESTIONS)}")

settings = interview_settings("my-interview")


def run(command) -> dict:
    """Run until the next pause or the end. When Groq is busy, continue where it stopped."""
    while True:
        try:
            return interview_graph.invoke(command, settings)
        except groq.RateLimitError:
            input("\nGroq's free requests are used up for now. Press Enter to try again, Ctrl+C to stop.")
            command = None  # None = continue from the saved state, without a new answer


state = run({"topics_left": topics})
while "__interrupt__" in state:
    kind = f"follow-up {state['follow_ups']}" if state["follow_ups"] else "new topic"
    print(f"\n[{state['topic']}, {kind}] {state['question']}")
    answer = ""
    while not answer:
        answer = input("Your answer: ").strip()
    state = run(Command(resume=answer))
    last = state["history"][-1]
    print(f"Score: {last['score']}/5. Tip: {last['tip']}")

print("\n--- Your report")
for topic, score in state["report"]["scores"].items():
    print(f"{topic:<12} {score}/5")
print("Practise more:", ", ".join(state["report"]["weak_topics"]) or f"nothing, every topic is {GOOD_SCORE} or higher")
