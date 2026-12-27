"""The API for the web page. It sends every step while it happens, one JSON object per line."""

import json
import logging
import uuid
from collections.abc import Iterator
from queue import SimpleQueue
from threading import Lock, Thread

import groq
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from langgraph.types import Command
from pydantic import BaseModel, Field, field_validator

from app.graph import GOOD_SCORE, interview_graph, interview_settings
from app.material import SearchNotAvailable
from app.questions import QUESTIONS

api = FastAPI(title="Interview Coach")

busy: set[str] = set()  # interviews that are running now
busy_lock = Lock()


class NewInterview(BaseModel):
    topics: list[str] = Field(min_length=1)

    @field_validator("topics")
    @classmethod
    def known_topics(cls, topics):
        if unknown := [topic for topic in topics if topic not in QUESTIONS]:
            raise ValueError(f"Unknown topic: {', '.join(unknown)}")
        return list(dict.fromkeys(topics))  # each topic only once


class Answer(BaseModel):
    answer: str = Field(min_length=1, max_length=5000)

    @field_validator("answer")
    @classmethod
    def not_empty(cls, answer):
        if not answer.strip():
            raise ValueError("The answer is empty")
        return answer.strip()


def show(interview_id: str) -> dict:
    """The saved interview, in the shape that the page needs."""
    saved = interview_graph.get_state(interview_settings(interview_id))
    state = saved.values
    if not state:
        raise HTTPException(404, "There is no interview with this id.")
    if interview_id in busy:
        status = "working"
    elif saved.interrupts:
        status = "waiting"  # for your answer
    else:
        status = "stopped" if saved.next else "done"  # stopped = something failed: it can continue
    return {
        "id": interview_id,
        "status": status,
        "topic": state.get("topic"),
        "topics_left": state["topics_left"],
        "question": state.get("question"),
        "follow_ups": state.get("follow_ups", 0),
        "history": state.get("history", []),
        "report": state.get("report"),
        "material": state.get("material"),
        "good_score": GOOD_SCORE,
    }


def steps(interview_id: str, command) -> Iterator[dict]:
    """Run the graph until the next pause or the end. Give back each step when it is done.

    subgraphs=True also reports what happens inside the agent, so we can show its searches.
    """
    for inside, update in interview_graph.stream(
        command, interview_settings(interview_id), stream_mode="updates", subgraphs=True
    ):
        for node, changes in update.items():
            if not inside and not node.startswith("__"):  # "__...__" is technical
                yield {"type": "step", "node": node, "changes": changes}
            elif inside and node == "model":
                for message in changes["messages"]:
                    for call in getattr(message, "tool_calls", []):
                        if call["name"] == "search_web":
                            yield {"type": "search", "query": str(call["args"].get("query", ""))}


def run_live(interview_id: str, command) -> StreamingResponse:
    """Send each step as one line. The last line is always the saved interview, also after a problem."""
    with busy_lock:
        if interview_id in busy:
            raise HTTPException(409, "This interview is still working on your last answer.")
        busy.add(interview_id)

    queue = SimpleQueue()  # the interview puts lines in, the page takes them out

    def work():
        problem = None
        try:
            for step in steps(interview_id, command):
                queue.put(step)
        except groq.RateLimitError:
            problem = "The free AI requests are used up for now. Your interview is saved: continue later."
        except SearchNotAvailable:
            problem = "The web search is not working. Your report is saved: try again later."
        except Exception:
            logging.exception("The interview failed")  # the details stay in the terminal
            problem = "Something went wrong. Your interview is saved: try to continue."
        busy.discard(interview_id)
        queue.put({"type": "interview", "problem": problem, **show(interview_id)})
        queue.put(None)  # the end

    # In its own thread, so the grading also finishes when you close the page
    Thread(target=work, daemon=True).start()

    def lines():
        while (line := queue.get()) is not None:
            yield json.dumps(line) + "\n"

    return StreamingResponse(lines(), media_type="application/x-ndjson")


@api.get("/topics")
def topics() -> list[str]:
    return list(QUESTIONS)


@api.post("/interviews")
def start(new: NewInterview):
    # Always a new id. An old one would mix two interviews
    return run_live(str(uuid.uuid4()), {"topics_left": new.topics})


@api.get("/interviews/{interview_id}")
def read(interview_id: str) -> dict:
    return show(interview_id)


@api.post("/interviews/{interview_id}/answer")
def answer(interview_id: str, body: Answer):
    if show(interview_id)["status"] != "waiting":
        raise HTTPException(409, "This interview is not waiting for an answer.")
    return run_live(interview_id, Command(resume=body.answer))


@api.post("/interviews/{interview_id}/continue")
def continue_(interview_id: str):
    show(interview_id)  # 404 for an unknown id
    return run_live(interview_id, None)
