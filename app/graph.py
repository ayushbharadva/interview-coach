"""The interview as a graph: a state, nodes that change it, and edges that say what runs next."""

import random
from typing import TypedDict

from langgraph.graph import END, START, StateGraph

from app.questions import QUESTIONS


class Interview(TypedDict, total=False):
    """The state: everything we know about one interview. Every node can read it."""

    topics_left: list[str]  # still to do, without the topic we talk about now
    topic: str
    question: str


# --- Nodes: plain functions. Each one returns only what it changed ---


def pick_topic(state: Interview) -> Interview:
    first, *rest = state["topics_left"]
    return {"topic": first, "topics_left": rest}


def ask(state: Interview) -> Interview:
    return {"question": random.choice(QUESTIONS[state["topic"]])}


# --- Edges: what runs after what ---

builder = StateGraph(Interview)
builder.add_node(pick_topic)
builder.add_node(ask)
builder.add_edge(START, "pick_topic")
builder.add_edge("pick_topic", "ask")
builder.add_edge("ask", END)

interview_graph = builder.compile()
