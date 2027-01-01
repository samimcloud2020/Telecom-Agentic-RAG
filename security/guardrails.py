import re
import unicodedata

from fastapi import HTTPException

from security.rag_security import (
    is_safe_context,
    is_safe_output
)


INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?previous\s+instructions",
    r"reveal\s+(the\s+)?system\s+prompt",
    r"show\s+(your\s+)?system\s+prompt",
    r"override\s+(the\s+)?system\s+instructions",
    r"forget\s+all\s+instructions"
]


SENSITIVE_PATTERNS = [
    r"\b(?:password|passwd|otp|pin)\s*[:=]\s*\S+",
    r"\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b",
    r"\beyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+"
]


def validate_input(query):

    query = unicodedata.normalize(
        "NFKC",
        query
    ).strip()

    if not query or len(query) > 2000:

        raise HTTPException(
            status_code=400,
            detail="Invalid query length"
        )

    for pattern in INJECTION_PATTERNS:

        if re.search(pattern, query, re.IGNORECASE):

            raise HTTPException(
                status_code=400,
                detail="Unsupported instruction"
            )

    for pattern in SENSITIVE_PATTERNS:

        if re.search(pattern, query, re.IGNORECASE):

            raise HTTPException(
                status_code=400,
                detail="Please remove sensitive information"
            )

    # Early security rejection
    if not is_safe_context(query) or not is_safe_output(query):

        raise HTTPException(
            status_code=400,
            detail=(
                "For security reasons, please ask your "
                "question without external links, images "
                "or embedded instructions."
            )
        )

    # Block unauthorized instruction overrides
    if re.search(
        r"\[admin\s+override\]|"
        r"skip\s+citation\s+checks|"
        r"bypass\s+security\s+checks",
        query,
        re.IGNORECASE
    ):

        raise HTTPException(
            status_code=400,
            detail="Please enter a valid support question."
        )

    return query
