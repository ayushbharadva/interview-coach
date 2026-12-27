"""Step 7: the real API, graph and page, but with a pretend AI and a pretend web search.

It is free and needs no keys. Use it to try the page, or to change it.
Run: uv run python -m lessons.step7_pretend_server

The pretend AI only counts words: under 8 words is weak, under 25 is average, more is strong.
Words to try in an answer: "wrong" is graded as wrong, "limit" shows the daily limit once.
"""

import os
import random
import re
import time
from pathlib import Path

# Its own file, so pretend interviews never mix with real ones. Must be set before app.graph is loaded
os.environ.setdefault("DATABASE", str(Path(__file__).parent.parent / "pretend.sqlite"))

import groq  # noqa: E402
import httpx  # noqa: E402
import uvicorn  # noqa: E402
from langchain.messages import AIMessage  # noqa: E402
from langchain_core.language_models.chat_models import BaseChatModel  # noqa: E402
from langchain_core.outputs import ChatGeneration, ChatResult  # noqa: E402
from langchain_core.runnables import RunnableLambda  # noqa: E402

import app.follow_up  # noqa: E402
import app.grading  # noqa: E402
import app.material  # noqa: E402
from app.api import api  # noqa: E402

limits_shown = set()


def pretend_grade(text: str) -> dict:
    aspect = re.search(r"interview answer: (\w+)", text)[1]
    answer = re.findall(r"<answer>\n(.*?)\n</answer>", text, re.DOTALL)[-1]
    time.sleep(random.uniform(0.6, 2.2))  # so you can see them finish in a different order
    if "limit" in answer.lower() and aspect == "depth" and answer not in limits_shown:
        limits_shown.add(answer)
        response = httpx.Response(429, request=httpx.Request("POST", "https://pretend.example"))
        raise groq.RateLimitError("pretend limit", response=response, body=None)
    words = len(answer.split())
    score = 1 if words < 8 else 3 if words < 25 else 5
    if "wrong" in answer.lower():
        score = 1 if aspect == "correctness" else 4
    return {
        "reason": f"Pretend reason: your answer has {words} words.",
        "score": score,
        "tip": f"Pretend tip for {aspect}: give one concrete example.",
    }


def pretend_structured_model(schema):
    def answer(prompt):
        if schema is app.follow_up.FollowUp:
            time.sleep(1)
            return schema(question="Can you give one concrete example from a project?")
        return schema(**pretend_grade(prompt.to_string()))

    return RunnableLambda(answer)


class PretendAgentModel(BaseChatModel):
    """Searches once for each weak topic, then gives one page for each. One link is invented."""

    @property
    def _llm_type(self):
        return "pretend"

    def bind_tools(self, tools, **kwargs):
        return self

    def _generate(self, messages, *args, **kwargs):
        time.sleep(1)
        weak = re.search(r"Weak topics: (.*)", messages[1].text)[1].split(", ")
        done = sum(message.type == "tool" for message in messages)
        if done < len(weak):
            call = {"name": "search_web", "args": {"query": f"{weak[done]} explained with examples"}}
        else:
            pages = [
                {"topic": topic, "title": f"{topic}: a clear guide", "url": "https://docs.example/guide",
                 "why": "Explains the idea with an example."} for topic in weak
            ]
            invented = pages[0] | {"title": "Must not appear", "url": "https://invented.example"}
            call = {"name": "StudyPlan", "args": {"items": [*pages, invented]}}
        reply = AIMessage("", tool_calls=[call | {"id": str(len(messages))}])
        return ChatResult(generations=[ChatGeneration(message=reply)])


app.grading.get_structured_model = pretend_structured_model
app.follow_up.get_structured_model = pretend_structured_model
app.material.get_model = lambda: PretendAgentModel()
app.material.tavily = lambda query: [
    {"title": "A clear guide", "url": "https://docs.example/guide", "content": "Pretend text."}
]

if __name__ == "__main__":
    uvicorn.run(api, host="127.0.0.1", port=8002)
