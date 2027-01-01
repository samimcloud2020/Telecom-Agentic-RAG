def recall_at_k(expected, retrieved, k=5):

    expected = set(expected)

    if not expected:
        return None

    found = expected.intersection(retrieved[:k])

    return len(found) / len(expected)


def precision_at_k(expected, retrieved, k=5):

    if not expected:
        return None

    found = set(expected).intersection(retrieved[:k])

    return len(found) / k


def reciprocal_rank(expected, retrieved, k=5):

    if not expected:
        return None

    expected = set(expected)

    for rank, item in enumerate(retrieved[:k], 1):

        if item in expected:
            return 1 / rank

    return 0.0


def hit_rate(expected, retrieved, k=5):

    if not expected:
        return None

    return float(
        bool(set(expected).intersection(retrieved[:k]))
    )


def keyword_coverage(answer, keywords):

    if not keywords:
        return None

    answer = answer.casefold()

    matched = sum(
        word.casefold() in answer
        for word in keywords
    )

    return matched / len(keywords)


def citation_precision(sources, expected):

    if not expected:
        return None

    if not sources:
        return 0.0

    relevant = sum(
        source.get("parent_id") in expected
        for source in sources
    )

    return relevant / len(sources)
