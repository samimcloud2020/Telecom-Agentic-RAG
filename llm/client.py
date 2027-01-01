import requests

from config.settings import (
    OLLAMA_BASE_URL,
    OLLAMA_MODEL,
    OLLAMA_TEMPERATURE,
    OLLAMA_MAX_TOKENS,
    OLLAMA_CONTEXT_SIZE,
    OLLAMA_NUM_THREADS
)


def generate_response(
    user_prompt,
    system_prompt="You are a helpful assistant.",
    temperature=OLLAMA_TEMPERATURE,
    max_tokens=OLLAMA_MAX_TOKENS
):

    payload = {
        "model": OLLAMA_MODEL,
        "messages": [
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": user_prompt
            }
        ],
        "think": False,
        "stream": False,
        "keep_alive": "30m",
        "options": {
            "temperature": temperature,
            "num_predict": max_tokens,
            "num_ctx": OLLAMA_CONTEXT_SIZE,
            "num_thread": OLLAMA_NUM_THREADS
        }
    }

    response = requests.post(
        f"{OLLAMA_BASE_URL}/api/chat",
        json=payload,
        timeout=(5, 300)
    )

    response.raise_for_status()

    result = response.json()

    if result.get("done_reason") == "length":
        return ""

    return result["message"]["content"].strip()


if __name__ == "__main__":

    import time

    while True:

        query = input("\nUser: ")

        if query.lower() == "exit":
            break

        start = time.perf_counter()

        answer = generate_response(
            user_prompt=query,
            system_prompt=(
                "You are an FTTH technical support "
                "assistant. Provide concise answers."
            )
        )

        elapsed = time.perf_counter() - start

        print("\nAssistant:", answer)
        print(f"\nLatency: {elapsed:.2f} seconds")
