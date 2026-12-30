from retrieval.service import retrieve_and_evaluate

queries = [
    "Why is LOS blinking red?",
    "Internet not working",
    "How to restart ONT?",
    "Optical fiber cable problem",
    "My broadband connection is down",
    "मेरा इंटरनेट काम नहीं कर रहा है",
    "How to cook biryani?",
    "Who won the cricket world cup?",
    "What is the capital of Japan?",
    "How to book a flight?"
]

for query in queries:

    result = retrieve_and_evaluate(
        query,
        access_group="internal"
    )

    print(
        f"{result['best_score']:.5f} | "
        f"{result['action']:10} | "
        f"{query}"
    )
