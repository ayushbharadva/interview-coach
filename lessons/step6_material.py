"""Step 6: LangChain inside LangGraph. New idea: one node of the graph is an agent.

A node is a plain function. So we can run only this one, with a made-up result of an interview.
It needs a Groq and a Tavily key, and uses about 3 requests and 1 credit.
Run: uv run --env-file .env python -m lessons.step6_material
"""

import groq

from app.material import find_material
from lessons.terminal import show_material

state = {
    "report": {"weak_topics": ["RAG"]},
    "history": [{
        "topic": "RAG",
        "question": "How do you decide how large the chunks should be?",
        "tip": "Explain the trade-off between small and large chunks, and how to test it.",
    }],
}
print("Weak topic: RAG. The agent searches...")
try:
    show_material(find_material(state)["material"])
except groq.RateLimitError:
    print("Groq's free requests are used up for now. Try again later.")
