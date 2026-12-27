"""Step 5: stop in the middle, and continue later. New idea: a checkpointer that writes to a file.

Give your interview a name. The name is the "thread_id", so the same name continues the same interview.
Start:    uv run --env-file .env python -m lessons.step5_restart monday RAG Python
Continue: uv run --env-file .env python -m lessons.step5_restart monday
"""

import sys

from app.graph import interview_graph, interview_settings
from lessons.terminal import check_topics, play

if len(sys.argv) < 2:
    sys.exit("Give your interview a name, for example: monday RAG Python")
name, *topics = sys.argv[1:]
settings = interview_settings(name)
saved = interview_graph.get_state(settings).values

if saved:
    # Never start again with a used name: the old and the new history would be mixed
    print(f'Continuing "{name}". Answers so far: {len(saved.get("history", []))}')
    if topics:
        print("The topics you typed are ignored. For a new interview, use a new name.")
    play(interview_graph, settings, None, material=True)
elif topics:
    check_topics(topics)
    print(f'Starting "{name}". Stop at any time with Ctrl+C, and continue with the same name.')
    play(interview_graph, settings, {"topics_left": topics}, material=True)
else:
    sys.exit(f'There is no interview "{name}" yet. Add topics to start one: {name} RAG Python')
