import re


def validate_answer(answer, sources):

    if not answer or not answer.strip():
        return False, "empty_answer"

    if "INSUFFICIENT_CONTEXT" in answer.upper():
        return False, "insufficient_context"

    valid_labels = {
        source["citation"]
        for source in sources
    }

    cited_labels = set(
        re.findall(r"\[(S\d+)\]", answer)
    )

    if not cited_labels:
        return False, "missing_citations"

    if not cited_labels.issubset(valid_labels):
        return False, "invalid_citations"

    return True, "valid"


def get_cited_sources(answer, sources):

    labels = set(
        re.findall(r"\[(S\d+)\]", answer)
    )

    return [
        source for source in sources
        if source["citation"] in labels
    ]
