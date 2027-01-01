# llm/client.py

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


def clean_response(text: str) -> str:

    if not text:
        return ""

    # Remove completed reasoning blocks
    text = re.sub(
        r"<think>.*?</think>",
        "",
        text,
        flags=re.DOTALL | re.IGNORECASE
    )

    # Reject incomplete reasoning blocks
    if re.search(
        r"</?think>",
        text,
        flags=re.IGNORECASE
    ):

        logger.warning(
            "Incomplete reasoning block detected"
        )

        return ""

    # Remove unnecessary answer prefixes
    text = re.sub(
        r"^\s*(final answer|answer|response)\s*:\s*",
        "",
        text,
        flags=re.IGNORECASE
    )

    # Remove excessive blank lines
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def generate_response(
    user_prompt: str,
    system_prompt: str = "You are a helpful assistant.",
    temperature: float = OLLAMA_TEMPERATURE,
    max_tokens: int = OLLAMA_MAX_TOKENS
) -> str:

    if not user_prompt or not user_prompt.strip():
        return ""

    start_time = time.perf_counter()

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

            "top_p": 0.9,

            "top_k": 40
        }
    }

    try:

        response = requests.post(
            f"{OLLAMA_BASE_URL.rstrip('/')}/api/chat",
            json=payload,
            timeout=(5, 300)
        )

        response.raise_for_status()

        result = response.json()

        if result.get("error"):

            logger.error(
                "Ollama returned an inference error"
            )

            raise RuntimeError(
                "Language model inference failed"
            )

        message = result.get("message") or {}

        content = message.get("content") or ""

        done_reason = result.get(
            "done_reason",
            "unknown"
        )

        generated_tokens = result.get(
            "eval_count",
            0
        )

        prompt_tokens = result.get(
            "prompt_eval_count",
            0
        )

        generation_duration = (
            result.get("eval_duration", 0) / 1e9
        )

        prompt_duration = (
            result.get("prompt_eval_duration", 0) / 1e9
        )

        tokens_per_second = (
            generated_tokens / generation_duration
            if generation_duration > 0
            else 0
        )

        elapsed = time.perf_counter() - start_time

        logger.info(
            "LLM generation | model=%s | "
            "prompt_tokens=%d | "
            "generated_tokens=%d | "
            "tokens_per_second=%.2f | "
            "prompt_duration=%.2fs | "
            "generation_duration=%.2fs | "
            "total_latency=%.2fs | "
            "done_reason=%s",
            OLLAMA_MODEL,
            prompt_tokens,
            generated_tokens,
            tokens_per_second,
            prompt_duration,
            generation_duration,
            elapsed,
            done_reason
        )

        # Reject incomplete generation
        if done_reason == "length":

            logger.warning(
                "LLM response truncated at %d tokens",
                generated_tokens
            )

            return ""

        if not result.get("done", False):

            logger.warning(
                "LLM generation did not complete"
            )

            return ""

        # Clean final response
        cleaned_response = clean_response(content)

        if not cleaned_response:

            logger.warning(
                "LLM returned empty final response"
            )

            return ""

        return cleaned_response

    except requests.exceptions.Timeout as exc:

        logger.error(
            "Ollama inference timeout"
        )

        raise RuntimeError(
            "Language model request timed out"
        ) from exc

    except requests.exceptions.ConnectionError as exc:

        logger.error(
            "Ollama connection failed"
        )

        raise RuntimeError(
            "Language model service unavailable"
        ) from exc

    except requests.exceptions.HTTPError as exc:

        logger.error(
            "Ollama HTTP error: %s",
            exc.response.status_code
            if exc.response is not None
            else "unknown"
        )

        raise RuntimeError(
            "Language model inference failed"
        ) from exc

    except requests.exceptions.JSONDecodeError as exc:

        logger.error(
            "Invalid JSON response from Ollama"
        )

        raise RuntimeError(
            "Invalid language model response"
        ) from exc

    except requests.exceptions.RequestException as exc:

        logger.error(
            "Ollama request failed: %s",
            type(exc).__name__
        )

        raise RuntimeError(
            "Language model request failed"
        ) from exc


def check_ollama_health() -> bool:

    try:

        response = requests.get(
            f"{OLLAMA_BASE_URL.rstrip('/')}/api/tags",
            timeout=(3, 10)
        )

        response.raise_for_status()

        models = response.json().get("models", [])

        return any(
            model.get("name") == OLLAMA_MODEL
            or model.get("model") == OLLAMA_MODEL
            for model in models
        )

    except requests.exceptions.RequestException:

        logger.error(
            "Ollama health check failed"
        )

        return False


if __name__ == "__main__":

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s"
    )

    print("=" * 60)
    print("SamimAI - Local LLM Client")
    print("Model:", OLLAMA_MODEL)
    print("Server:", OLLAMA_BASE_URL)
    print("Context Window:", OLLAMA_CONTEXT_SIZE)
    print("Maximum Tokens:", OLLAMA_MAX_TOKENS)
    print("CPU Threads:", OLLAMA_NUM_THREADS)
    print("Thinking Mode: Disabled")
    print("=" * 60)

    if not check_ollama_health():

        print("Ollama service or configured model unavailable.")

        raise SystemExit(1)

    print("\nOllama connected successfully.")
    print("Type 'exit' to quit.")

    while True:

        try:

            query = input("\nUser: ").strip()

            if query.lower() in {"exit", "quit"}:
                break

            if not query:
                continue

            start = time.perf_counter()

            answer = generate_response(
                user_prompt=query,
                system_prompt=(
                    "You are a BSNL FTTH customer support "
                    "assistant. Give concise, direct answers. "
                    "Do not output internal reasoning or analysis. "
                    "Never invent prices, plans or technical facts. "
                    "If information is unavailable, say so."
                )
            )

            elapsed = time.perf_counter() - start

            print(
                "\nAssistant:",
                answer or "No complete response generated."
            )

            print(
                "Latency:",
                round(elapsed, 2),
                "seconds"
            )

        except KeyboardInterrupt:

            print("\nExiting...")
            break

        except RuntimeError as error:

            print("\nError:", error)
