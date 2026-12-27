"""The one place where we choose the AI model."""

import os

from langchain.chat_models import init_chat_model

# "provider:model". Or for one run only: MODEL=groq:openai/gpt-oss-20b uv run ...
MODEL = os.getenv("MODEL", "groq:openai/gpt-oss-120b")


def get_model():
    # temperature 0 = steady answers. max_retries = wait and try again when Groq is busy
    return init_chat_model(MODEL, temperature=0, max_retries=5)


def get_structured_model(schema):
    """A model that answers in the shape of `schema`, not in free text."""
    return get_model().with_structured_output(schema, method="json_schema", strict=True)
