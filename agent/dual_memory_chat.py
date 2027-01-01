import uuid

from agent.dual_memory import run_dual_memory_agent

from memory.short_term import (
    get_history,
    clear_history
)

from memory.long_term import (
    get_memories,
    delete_memories
)

from memory.manager import (
    prepare_summary,
    remember_summary
)


def main():

    user_id = "test_user_001"
    access_group = "internal"
    session_id = str(uuid.uuid4())

    print("=" * 60)
    print("BSNL FTTH - DUAL MEMORY AGENTIC RAG")
    print("Session:", session_id)
    print("/history /remember /memory /resume")
    print("/new /clear /forget /exit")
    print("=" * 60)

    while True:

        query = input("\nUser: ").strip()

        if not query:
            continue

        if query in {"/exit", "exit"}:
            break

        try:

            if query == "/new":

                session_id = str(uuid.uuid4())

                print("New Session:", session_id)
                continue

            if query == "/history":

                history = get_history(
                    user_id,
                    session_id,
                    access_group
                )

                print(history)
                continue

            if query == "/clear":

                clear_history(
                    user_id,
                    session_id,
                    access_group
                )

                print("Current session cleared.")
                continue

            if query == "/remember":

                summary = prepare_summary(
                    user_id,
                    session_id,
                    access_group
                )

                if not summary:
                    print("No useful issue to remember.")
                    continue

                print("\nProposed memory:")
                print(summary)

                confirm = input(
                    "\nSave this memory? (yes/no): "
                )

                if confirm.lower() == "yes":

                    remember_summary(
                        user_id,
                        session_id,
                        access_group,
                        summary
                    )

                    print("Long-term memory saved.")

                continue

            if query == "/memory":

                memories = get_memories(
                    user_id,
                    access_group
                )

                if not memories:
                    print("No saved memories.")

                for memory in memories:

                    print("\nMemory ID:", memory["id"])
                    print("Summary:", memory["summary"])
                    print("Updated:", memory["updated_at"])

                continue

            if query == "/forget":

                count = delete_memories(
                    user_id,
                    access_group
                )

                clear_history(
                    user_id,
                    session_id,
                    access_group
                )

                print("Deleted memories:", count)
                print("Current session cleared.")
                continue

            resume = query == "/resume"

            if resume:
                query = (
                    "Continue troubleshooting "
                    "my previous issue."
                )

            result = run_dual_memory_agent(
                query=query,
                user_id=user_id,
                session_id=session_id,
                access_group=access_group,
                resume=resume
            )

            print("\nAssistant:")
            print(result["answer"])

            for source in result.get("sources", []):

                print(
                    f"[{source['citation']}] "
                    f"{source['source']}"
                )

            print("\n" + "-" * 50)

            print("Status:", result["status"])

            print(
                "Short-Term History:",
                result.get("history_turns", 0)
            )

            print(
                "Long-Term Memory Used:",
                result["long_term_memory_used"]
            )

            print(
                "Contextual Query:",
                result.get("contextual_query", "")
            )

            print(
                "Execution:",
                " -> ".join(result["execution_path"])
            )

        except Exception as error:

            print("Error:", error)


if __name__ == "__main__":
    main()
