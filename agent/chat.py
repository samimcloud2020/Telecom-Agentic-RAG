from agent.service import run_agent


def main():

    print("=" * 60)
    print("BSNL FTTH - AGENTIC RAG CHATBOT")
    print("LangGraph + Ollama + Qwen3-4B")
    print("Type exit to quit")
    print("=" * 60)

    while True:

        query = input("\nUser: ").strip()

        if query.lower() in {"exit", "quit"}:
            break

        try:

            result = run_agent(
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

            print("\n" + "-" * 55)

            print("Intent:", result["intent"])
            print("Status:", result["status"])
            print("Retries:", result["retry_count"])
            print("Score:", result["best_score"])

            if result["retry_count"]:

                print(
                    "Rewritten Query:",
                    result["final_query"]
                )

            print(
                "Execution Path:",
                " -> ".join(result["execution_path"])
            )

            print("Latency:", result["latency"], "seconds")

            print("-" * 55)

        except Exception as error:

            print("Error:", error)


if __name__ == "__main__":
    main()
