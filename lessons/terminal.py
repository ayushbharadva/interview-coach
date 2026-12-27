"""Play an interview in the terminal. Steps 4 and 5 use this."""

import sys

import groq
from langgraph.types import Command

from app.graph import GOOD_SCORE
from app.questions import QUESTIONS


def check_topics(topics: list[str]) -> list[str]:
    unknown = [topic for topic in topics if topic not in QUESTIONS]
    if unknown:
        sys.exit(f"Unknown topic: {', '.join(unknown)}. Choose from: {', '.join(QUESTIONS)}")
    return topics


def play(graph, settings: dict, start: dict | None) -> None:
    """Run the interview to the end. start=None continues a saved one."""

    def run(command) -> dict:
        """Run until the next pause or the end. When Groq is busy, continue where it stopped."""
        while True:
            try:
                return graph.invoke(command, settings)
            except groq.RateLimitError:
                input("\nGroq's free requests are used up for now. Press Enter to try again, Ctrl+C to stop.")
                command = None  # None = continue from the saved state, without a new answer

    state = run(start)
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
    weak = ", ".join(state["report"]["weak_topics"])
    print("Practise more:", weak or f"nothing, every topic is {GOOD_SCORE} or higher")
