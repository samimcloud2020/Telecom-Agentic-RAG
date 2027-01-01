from memory.short_term import get_history

from memory.long_term import (
    save_memory,
    get_memories
)

from memory.summarizer import summarize_history


def prepare_summary(
    user_id,
    session_id,
    access_group
):

    history = get_history(
        user_id,
        session_id,
        access_group
    )

    if not history:
        return None

    return summarize_history(history)


def remember_summary(
    user_id,
    session_id,
    access_group,
    summary
):

    return save_memory(
        user_id=user_id,
        access_group=access_group,
        session_id=session_id,
        summary=summary,
        memory_type="issue"
    )


def recall_previous_issue(
    user_id,
    access_group
):

    memories = get_memories(
        user_id=user_id,
        access_group=access_group
    )

    if not memories:
        return None

    return memories[0]["summary"]
