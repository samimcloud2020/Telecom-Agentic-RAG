from rag.service import ask_rag


def main():

    print("=" * 60)
    print("BSNL FTTH - RAG CHATBOT")
    print("Model: Qwen3-4B | Ollama")
    print("Type 'exit' to quit")
    print("=" * 60)

    while True:

        query = input("\nUser: ").strip()

        if query.lower() in {"exit", "quit"}:
            break

        if not query:
            continue

        try:

            result = ask_rag(
                query=query,
                access_group="internal"
            )

            print("\nAssistant:")
            print(result["answer"])

            if result["sources"]:

                print("\nSources:")

                for source in result["sources"]:

                    print(
                        f"[{source['citation']}] "
                        f"{source['source']}"
                    )

            print("\n" + "-" * 50)

            print("Status:", result["status"])

            print(
                "Relevance Score:",
                round(result.get("best_score", 0), 4)
            )

            print(
                "Retrieval Time:",
                result.get("retrieval_latency", 0),
                "seconds"
            )

            print(
                "Generation Time:",
                result.get("generation_latency", 0),
                "seconds"
            )

            print(
                "Total Time:",
                result.get("total_latency", 0),
                "seconds"
            )

            print("-" * 50)

        except Exception as error:

            print("\nError:", error)


if __name__ == "__main__":
    main()
