import json
import time
import math
import requests

from pathlib import Path
from getpass import getpass
from statistics import mean, median
from datetime import datetime
from collections import Counter


BASE_URL = "https://chat.samimai.in/api/v1"

QUESTIONS = [
    "What is FTTH?",
    "Why is my LOS indicator blinking red?",
    "My internet connection is not working.",
    "How do I restart my ONT?",
    "What should I do if the fiber connection fails?"
]


username = input("Test username: ")

password = getpass("Password: ")

login = requests.post(
    f"{BASE_URL}/auth/login",
    json={
        "username": username,
        "password": password
    },
    timeout=15
)

login.raise_for_status()

del password

token = login.json()["access_token"]

headers = {
    "Authorization": f"Bearer {token}"
}


def percentile(values, percent):

    ordered = sorted(values)

    index = math.ceil(
        len(ordered) * percent / 100
    ) - 1

    return ordered[max(0, index)]


def test_question(question):

    session_response = requests.post(
        f"{BASE_URL}/session",
        headers=headers,
        timeout=15
    )

    session_response.raise_for_status()

    session_id = session_response.json()["session_id"]

    start = time.perf_counter()

    response = requests.post(
        f"{BASE_URL}/chat",
        headers=headers,
        json={
            "session_id": session_id,
            "query": question
        },
        timeout=300
    )

    elapsed = time.perf_counter() - start

    try:
        data = response.json()
    except ValueError:
        data = {}

    return {
        "question": question,
        "http_status": response.status_code,
        "agent_status": data.get("status", "error"),
        "latency": round(elapsed, 3),
        "backend_latency": data.get("latency"),
        "retries": data.get("retry_count"),
        "citations": len(data.get("sources", []))
    }


results = []

for index, question in enumerate(QUESTIONS, 1):

    print(f"\nRunning test {index}/{len(QUESTIONS)}")

    try:

        result = test_question(question)

    except requests.RequestException as error:

        result = {
            "question": question,
            "http_status": 0,
            "agent_status": "error",
            "latency": None,
            "error": type(error).__name__
        }

    results.append(result)

    print(json.dumps(result, indent=2))

    time.sleep(3)


successful = [
    item for item in results
    if item["http_status"] == 200
]

latencies = [
    item["latency"] for item in successful
]

summary = {
    "total_requests": len(results),
    "http_success": len(successful),
    "http_errors": len(results) - len(successful),

    "success_rate_percent": round(
        len(successful) / len(results) * 100, 2
    ),

    "average_latency": (
        round(mean(latencies), 3)
        if latencies else None
    ),

    "median_latency": (
        round(median(latencies), 3)
        if latencies else None
    ),

    "p95_latency": (
        percentile(latencies, 95)
        if latencies else None
    ),

    "maximum_latency": (
        max(latencies) if latencies else None
    ),

    "agent_status": dict(
        Counter(
            item["agent_status"]
            for item in results
        )
    )
}

print("\n" + "=" * 55)
print("API PERFORMANCE SUMMARY")
print("=" * 55)

print(json.dumps(summary, indent=2))

timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

report = Path(
    f"performance/reports/api_{timestamp}.json"
)

report.write_text(
    json.dumps(
        {
            "summary": summary,
            "results": results
        },
        indent=2
    )
)

print("\nReport saved:", report)
