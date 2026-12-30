import time
import requests

from statistics import mean

URL = "http://127.0.0.1:11434/api/chat"

questions = [
    "Explain FTTH in three sentences.",
    "Explain the purpose of an ONT.",
    "What is an optical fiber cable?"
]

speeds = []
latencies = []

for question in questions:

    start = time.perf_counter()

    response = requests.post(
        URL,
        json={
            "model": "qwen3:4b",
            "messages": [
                {
                    "role": "user",
                    "content": question
                }
            ],
            "stream": False,
            "think": False,
            "options": {
                "temperature": 0,
                "num_predict": 100,
                "num_ctx": 8192,
                "num_thread": 3
            }
        },
        timeout=300
    )

    response.raise_for_status()

    result = response.json()

    elapsed = time.perf_counter() - start

    tokens = result.get("eval_count", 0)

    duration = result.get("eval_duration", 0) / 1e9

    speed = tokens / duration if duration else 0

    prompt_duration = (
        result.get("prompt_eval_duration", 0) / 1e9
    )

    speeds.append(speed)
    latencies.append(elapsed)

    print("\n" + "=" * 50)
    print("Question:", question)
    print("Generated Tokens:", tokens)
    print("Tokens/Second:", round(speed, 2))
    print("Prompt Processing:", round(prompt_duration, 2))
    print("Total Latency:", round(elapsed, 2))

print("\n" + "=" * 50)
print("OLLAMA BENCHMARK SUMMARY")
print("Average Tokens/Second:", round(mean(speeds), 2))
print("Average Latency:", round(mean(latencies), 2))
