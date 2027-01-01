from memory.long_term import cleanup_expired_memories


if __name__ == "__main__":

    count = cleanup_expired_memories()

    print(f"Expired memories deleted: {count}")
