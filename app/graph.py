"""The interview as a graph: a state, nodes that change it, and edges that say what runs next."""

import operator
import os
import random
import sqlite3
from pathlib import Path
from typing import Annotated, Literal, TypedDict

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import interrupt

from app.follow_up import follow_up
from app.grading import ASPECTS, make_grader
from app.material import find_material
from app.questions import QUESTIONS

GOOD_SCORE = 3.5  # from here an answer is strong enough
MAX_FOLLOW_UPS = 2  # for each topic. This limit ends the loop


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
    follow_ups: int  # how many we asked about this topic
    history: Annotated[list[dict], operator.add]  # every answer. This reducer adds to the list
    report: dict
    material: list[dict]  # what to read for the weak topics


# --- Nodes: plain functions. Each one returns only what it changed ---


def pick_topic(state: Interview) -> Interview:
    first, *rest = state["topics_left"]
    return {"topic": first, "topics_left": rest, "follow_ups": 0}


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
    score = round(min(average, limit), 1)
    turn = {name: state[name] for name in ("topic", "question", "answer")}
    return {
        "score": score,
        "tip": weakest["tip"],
        "history": [turn | {"score": score, "tip": weakest["tip"], "grades": state["grades"]}],
    }


def decide(state: Interview) -> Literal["follow_up", "pick_topic", "report"]:
    """Not a node: it changes nothing. It only says which node runs next."""
    if state["score"] < GOOD_SCORE and state["follow_ups"] < MAX_FOLLOW_UPS:
        return "follow_up"
    if state["topics_left"]:
        return "pick_topic"
    return "report"


def report(state: Interview) -> Interview:
    """The end: the average score for each topic, and which topics are weak."""
    scores = {}
    for turn in state["history"]:
        scores.setdefault(turn["topic"], []).append(turn["score"])
    averages = {topic: round(sum(all_) / len(all_), 1) for topic, all_ in scores.items()}
    weak = [topic for topic, average in averages.items() if average < GOOD_SCORE]
    return {"report": {"scores": averages, "weak_topics": weak}}


def needs_material(state: Interview) -> Literal["find_material", "__end__"]:
    return "find_material" if state["report"]["weak_topics"] else END


# --- Edges: what runs after what ---

builder = StateGraph(Interview)
builder.add_node(pick_topic)
builder.add_node(ask)
builder.add_node(wait_for_answer)
builder.add_node(combine)
builder.add_node(follow_up)
builder.add_node(report)
builder.add_node(find_material)
graders = [f"grade_{aspect}" for aspect in ASPECTS]
for name, aspect in zip(graders, ASPECTS):
    builder.add_node(name, make_grader(aspect))

builder.add_edge(START, "pick_topic")
builder.add_edge("pick_topic", "ask")
builder.add_edge("ask", "wait_for_answer")
for name in graders:
    builder.add_edge("wait_for_answer", name)  # three edges from one node = all three run at once
builder.add_edge(graders, "combine")  # a list = wait until all of them are done
builder.add_conditional_edges("combine", decide)  # decide returns the name of the next node
builder.add_edge("follow_up", "wait_for_answer")  # back up: this makes the loop
builder.add_conditional_edges("report", needs_material)
builder.add_edge("find_material", END)

# The checkpointer saves the state after each step, here in a file. So an interview survives a restart
DATABASE = os.getenv("DATABASE", str(Path(__file__).parent.parent / "interviews.sqlite"))
# check_same_thread=False: the graders run in other threads. SqliteSaver lets only one write at a time
connection = sqlite3.connect(DATABASE, check_same_thread=False)
interview_graph = builder.compile(checkpointer=SqliteSaver(connection))


def interview_settings(interview_id: str) -> dict:
    # "thread_id" is LangGraph's name for "which interview is this?"
    return {"configurable": {"thread_id": interview_id}}
