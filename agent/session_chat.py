import uuid

from agent.session import run_session_agent

from memory.short_term import (
    get_history,
    clear_history,
    get_session_ttl
)


def main():

    user_id = "test_user_001"
    session_id = str(uuid.uuid4())
    access_group = "internal"

    print("=" * 60)
    print("BSNL FTTH - MEMORY ENABLED AGENTIC RAG")
    print("Session:", session_id)
    print("Commands: /history /clear /new /ttl /exit")
    print("=" * 60)

    while True:

        query = input("\nUser: ").strip()

        if not query:
            continue

        if query in {"/exit", "exit"}:
            break

        if query == "/history":

            history = get_history(
                user_id, session_id, access_group
            )

            for turn in history:
                print("\nUser:", turn["user"])
                print("Assistant:", turn["assistant"])

            continue

        if query == "/clear":

            clear_history(
                user_id, session_id, access_group
            )

            print("Memory cleared.")
            continue

        if query == "/new":

            session_id = str(uuid.uuid4())

            print("New session:", session_id)
            continue

        if query == "/ttl":

            print("TTL:", get_session_ttl(
                user_id, session_id, access_group
            ))

            continue

        try:

            result = run_session_agent(
                query=query,
                user_id=user_id,
                session_id=session_id,
                access_group=access_group
            )

            print("\nAssistant:")
            print(result["answer"])

            for source in result.get("sources", []):

                print(
                    f"[{source['citation']}] "
                    f"{source['source']}"
                )

            print("\n" + "-" * 50)

            print("Intent:", result["intent"])
            print("Status:", result["status"])
            print("History Turns:", result["history_turns"])

            print(
                "Contextual Query:",
                result["contextual_query"]
            )

            print("Retries:", result["retry_count"])

            print(
                "Execution Path:",
                " -> ".join(result["execution_path"])
            )

            print("Latency:", result["latency"], "seconds")

        except Exception as error:

            print("Error:", error)


if __name__ == "__main__":
    main()
