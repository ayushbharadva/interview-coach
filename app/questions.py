"""The topics you can choose, and the first questions for each one."""

QUESTIONS = {
    "Python": [
        "What is the difference between a list and a generator, and when do you use a generator?",
        "What does async/await do, and when does it not make your code faster?",
        "What is a decorator? Give an example of when you would write one.",
    ],
    "LLM basics": [
        "What is a token, and why does it matter for cost and speed?",
        "What does temperature change, and when would you set it to 0?",
        "Why do language models make things up, and how can you reduce it?",
    ],
    "RAG": [
        "What is RAG, and which problem does it solve?",
        "How do you decide how large the chunks should be?",
        "The answer of your RAG app is wrong. How do you find out if search or the model is the problem?",
    ],
    "Agents": [
        "What is the difference between a fixed chain and an agent?",
        "How do you stop an agent from running forever or costing too much?",
        "What is prompt injection, and how do you protect an agent that reads web pages?",
    ],
}
