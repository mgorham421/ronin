from ollama import chat


def get_ollama_reply(
    model: str,
    messages: list[dict[str, str]],
) -> str:
    response = chat(
        model=model,
        messages=messages,
    )

    return response["message"]["content"]