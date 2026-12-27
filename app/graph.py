"""The interview as a graph: a state, nodes that change it, and edges that say what runs next."""

import operator
import random
from typing import Annotated, TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import interrupt

from app.grading import ASPECTS, make_grader
from app.questions import QUESTIONS


class Interview(TypedDict, total=False):
    """The state: everything we know about one interview. Every node can read it."""

    topics_left: list[str]  # still to do, without the topic we talk about now
    topic: str
    question: str
    answer: str
    # Three graders write here at the same time. operator.or_ is the reducer: it joins their
    # dicts (a | b). Without it, LangGraph would not know whose value to keep
    grades: Annotated[dict[str, dict], operator.or_]
    score: float
    tip: str


# --- Nodes: plain functions. Each one returns only what it changed ---


def pick_topic(state: Interview) -> Interview:
    first, *rest = state["topics_left"]
    return {"topic": first, "topics_left": rest}


def ask(state: Interview) -> Interview:
    return {"question": random.choice(QUESTIONS[state["topic"]])}


def wait_for_answer(state: Interview) -> Interview:
    """Pause here until the person answers.

    After the pause, this node runs again from its first line. So it must not do anything else:
    a random question picked here would be a different one the second time.
    """
    return {"answer": interrupt(state["question"])}


def combine(state: Interview) -> Interview:
    """Runs once, when all three graders are done. Plain Python, no AI."""
    grades = [state["grades"][aspect] for aspect in ASPECTS]
    weakest = min(grades, key=lambda grade: grade["score"])
    average = sum(grade["score"] for grade in grades) / len(grades)
    # A wrong answer must not pass because it sounds good
    limit = state["grades"]["correctness"]["score"] + 1.0
    return {
        "score": round(min(average, limit), 1),
        "tip": weakest["tip"],
    }


# --- Edges: what runs after what ---

builder = StateGraph(Interview)
builder.add_node(pick_topic)
builder.add_node(ask)
builder.add_node(wait_for_answer)
builder.add_node(combine)
graders = [f"grade_{aspect}" for aspect in ASPECTS]
for name, aspect in zip(graders, ASPECTS):
    builder.add_node(name, make_grader(aspect))

builder.add_edge(START, "pick_topic")
builder.add_edge("pick_topic", "ask")
builder.add_edge("ask", "wait_for_answer")
for name in graders:
    builder.add_edge("wait_for_answer", name)  # three edges from one node = all three run at once
builder.add_edge(graders, "combine")  # a list = wait until all of them are done
builder.add_edge("combine", END)

# The checkpointer saves the state after each step. Without it, a paused interview can't continue
interview_graph = builder.compile(checkpointer=InMemorySaver())


def interview_settings(interview_id: str) -> dict:
    # "thread_id" is LangGraph's name for "which interview is this?"
    return {"configurable": {"thread_id": interview_id}}
