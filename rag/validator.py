# rag/validator.py

import re
import logging

from security.rag_security import is_safe_output


logger = logging.getLogger(__name__)


REASONING_PATTERNS = [
    r"</?think>",
    r"^\s*let me (analyze|analyse|think|check|review)",
    r"^\s*i need to (find|determine|analyze|check)",
    r"^\s*the user (is asking|wants|asked)",
    r"^\s*user question\s*:",
    r"^\s*looking at the (context|knowledge)",
    r"^\s*i['’]ll (structure|format|analyze)",
    r"^\s*my reasoning\s*:",
    r"^\s*my analysis\s*:",
    r"^\s*chain of thought\s*:",
    r"^\s*internal reasoning\s*:",
    r"^\s*let me double-check",
    r"^\s*let me make sure"
]


CITATION_PATTERN = re.compile(
    r"\[\s*(S\d+(?:\s*,\s*S\d+)*)\s*\]",
    flags=re.IGNORECASE
)


def extract_citations(answer: str) -> set[str]:

    if not answer:
        return set()

    citations = set()

    matches = CITATION_PATTERN.findall(answer)

    for match in matches:

        for label in match.split(","):

            citations.add(
                label.strip().upper()
            )

    return citations


def validate_answer(
    answer: str,
    sources: list
) -> tuple[bool, str]:

    # 1. Validate answer format
    if not isinstance(answer, str) or not answer.strip():

        logger.warning(
            "RAG validation failed: empty_answer"
        )

        return False, "empty_answer"

    answer = answer.strip()

    # 2. Detect insufficient context
    if re.fullmatch(
        r"INSUFFICIENT_CONTEXT[.!]?",
        answer,
        flags=re.IGNORECASE
    ):

        logger.warning(
            "RAG validation failed: insufficient_context"
        )

        return False, "insufficient_context"

    # 3. Output security validation
    if not is_safe_output(answer):

        logger.warning(
            "RAG validation failed: unsafe_output"
        )

        return False, "unsafe_output"

    # 4. Prevent internal reasoning exposure
    for pattern in REASONING_PATTERNS:

        if re.search(
            pattern,
            answer,
            flags=re.IGNORECASE | re.MULTILINE
        ):

            logger.warning(
                "RAG validation failed: reasoning_detected"
            )

            return False, "reasoning_detected"

    # 5. Verify retrieved sources exist
    if not sources:

        logger.warning(
            "RAG validation failed: no_sources"
        )

        return False, "no_sources"

    # 6. Extract valid source labels
    valid_labels = {
        str(source["citation"]).strip().upper()
        for source in sources
        if isinstance(source, dict)
        and source.get("citation")
        and re.fullmatch(
            r"S[1-9]\d*",
            str(source["citation"]).strip(),
            flags=re.IGNORECASE
        )
    }

    if not valid_labels:

        logger.warning(
            "RAG validation failed: invalid_source_metadata"
        )

        return False, "invalid_source_metadata"

    # 7. Extract generated citations
    cited_labels = extract_citations(answer)

    if not cited_labels:

        logger.warning(
            "RAG validation failed: missing_citations"
        )

        return False, "missing_citations"

    # 8. Reject fabricated citation labels
    invalid_labels = cited_labels - valid_labels

    if invalid_labels:

        logger.warning(
            "RAG validation failed: invalid_citations"
        )

        return False, "invalid_citations"

    # 9. Reject malformed citation references
    remaining_text = CITATION_PATTERN.sub("", answer)

    if re.search(
        r"\[\s*S\d+",
        remaining_text,
        flags=re.IGNORECASE
    ):

        logger.warning(
            "RAG validation failed: malformed_citations"
        )

        return False, "malformed_citations"

    # 10. Reject responses containing only citations
    if not re.search(r"\w", remaining_text):

        logger.warning(
            "RAG validation failed: missing_answer_content"
        )

        return False, "missing_answer_content"

    # 11. Reject incomplete context markers
    if "INSUFFICIENT_CONTEXT" in answer.upper():

        logger.warning(
            "RAG validation failed: insufficient_context"
        )

        return False, "insufficient_context"

    # Citation validity does not guarantee factual correctness.
    logger.info(
        "RAG validation successful | "
        "available_sources=%d | "
        "cited_sources=%d | "
        "answer_length=%d",
        len(valid_labels),
        len(cited_labels),
        len(answer)
    )

    return True, "valid"


def get_cited_sources(
    answer: str,
    sources: list
) -> list:

    if not answer or not sources:
        return []

    cited_labels = extract_citations(answer)

    if not cited_labels:
        return []

    selected_sources = []

    seen_labels = set()

    for source in sources:

        if not isinstance(source, dict):
            continue

        label = str(
            source.get("citation", "")
        ).strip().upper()

        if label not in cited_labels:
            continue

        if label in seen_labels:
            continue

        selected_sources.append(source)

        seen_labels.add(label)

    return selected_sources
