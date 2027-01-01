import re
import time
import logging

import requests

from config.settings import (
    OLLAMA_BASE_URL,
    OLLAMA_MODEL,
    OLLAMA_TEMPERATURE,
    OLLAMA_MAX_TOKENS,
    OLLAMA_CONTEXT_SIZE,
    OLLAMA_NUM_THREADS
)


logger = logging.getLogger(__name__)


def clean_response(text):

    if not text:
        return ""

    # Remove completed thinking blocks
    text = re.sub(
        r"<think>.*?</think>",
        "",
        text,
        flags=re.DOTALL | re.IGNORECASE
    )

    # Reject incomplete thinking blocks
    if re.search(
        r"</?think>",
        text,
        flags=re.IGNORECASE
    ):

        logger.warning(
            "LLM returned incomplete reasoning block"
        )

        return ""

    # Remove unnecessary answer prefixes
    text = re.sub(
        r"^\s*(final answer|answer)\s*:\s*",
        "",
        text,
        flags=re.IGNORECASE
    )

    return text.strip()


def generate_response(
    user_prompt,
    system_prompt="You are a helpful assistant.",
    temperature=OLLAMA_TEMPERATURE,
    max_tokens=OLLAMA_MAX_TOKENS
):

    start = time.perf_counter()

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
            "num_thread": OLLAMA_NUM_THREADS,
            "repeat_penalty": 1.1,
            "top_p": 0.9
        }
    }

    try:

        response = requests.post(
            f"{OLLAMA_BASE_URL}/api/chat",
            json=payload,
            timeout=(5, 300)
        )

        response.raise_for_status()

<<<<<<< HEAD
    if result.get("done_reason") == "length":
        return ""

    return result["message"]["content"].strip()
=======
        result = response.json()

        message = result.get("message", {})

        content = message.get("content", "")

        done_reason = result.get(
            "done_reason", "unknown"
        )

        generated_tokens = result.get(
            "eval_count", 0
        )

        prompt_tokens = result.get(
            "prompt_eval_count", 0
        )

        elapsed = time.perf_counter() - start

        logger.warning(
            "LLM generation | model=%s | "
            "prompt_tokens=%s | generated_tokens=%s | "
            "reason=%s | latency=%.2fs",
            OLLAMA_MODEL,
            prompt_tokens,
            generated_tokens,
            done_reason,
            elapsed
        )

        # Prevent incomplete responses
        if done_reason == "length":

            logger.warning(
                "LLM output truncated at %s tokens",
                generated_tokens
            )

            return ""

        cleaned = clean_response(content)

        if not cleaned:

            logger.warning(
                "LLM returned empty final response"
            )

            return ""

        return cleaned

    except requests.exceptions.Timeout:

        logger.error("Ollama inference timeout")

        raise RuntimeError(
            "Language model request timed out"
        )

    except requests.exceptions.ConnectionError:

        logger.error("Ollama connection failed")

        raise RuntimeError(
            "Language model service unavailable"
        )

    except requests.exceptions.HTTPError:

        logger.error(
            "Ollama HTTP error: %s",
            response.status_code
        )

        raise RuntimeError(
            "Language model inference failed"
        )
>>>>>>> b61248f (Update agentic-rag changes from EC2)


if __name__ == "__main__":

    while True:

        query = input("\nUser: ").strip()

        if query.lower() == "exit":
            break

        if not query:
            continue

        start = time.perf_counter()

        answer = generate_response(
            user_prompt=query,
            system_prompt=(
                "You are an FTTH support assistant. "
                "Give only a short direct answer. "
                "Do not explain your reasoning."
            )
        )

        print("\nAssistant:", answer)

        print(
            "Latency:",
            round(time.perf_counter() - start, 2),
            "seconds"
        )
