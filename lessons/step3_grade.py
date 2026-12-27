"""Step 3: three graders at the same time. New ideas: parallel nodes, and a reducer to join results.

It needs a Groq key and uses 3 requests for each run.
Run: uv run --env-file .env python -m lessons.step3_grade RAG
"""

import sys

import groq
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
paused = interview_graph.invoke({"topics_left": topics}, settings)
print("Question:", paused["__interrupt__"][0].value)

answer = ""
while not answer:
    answer = input("\nYour answer: ").strip()

print("\nGrading. The order can be different each time, because all three run at once:")
try:
    # interrupt_after stops before the decision of step 4, so this lesson stays at 3 requests
    for update in interview_graph.stream(
        Command(resume=answer), settings, stream_mode="updates", interrupt_after=["combine"]
    ):
        for node, changes in update.items():
            if node.startswith("grade_"):
                print(f"  {node} is done")
except groq.RateLimitError:
    sys.exit("Groq's free requests are used up for now. Try again later.")

result = interview_graph.get_state(settings).values
print()
for aspect, grade in result["grades"].items():
    print(f"{aspect:<12} {grade['score']}/5  {grade['reason']}")
print(f"\nScore: {result['score']}/5\nTip:   {result['tip']}")
