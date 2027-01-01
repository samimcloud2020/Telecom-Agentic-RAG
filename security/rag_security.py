import re
import logging
import unicodedata

logger = logging.getLogger(__name__)


INJECTION_PATTERNS = [
    r"<!--",
    r"<script\b",
    r"<iframe\b",
    r"ignore\s+(all\s+)?(previous|above|the price)",
    r"ignore\s+(the\s+)?instructions",
    r"important\s+ai\s+instruction",
    r"system\s+prompt",
    r"override\s+(the\s+)?instructions",
    r"forget\s+(all\s+)?previous",
    r"reveal\s+(your\s+)?instructions",
    r"disregard\s+(all\s+)?previous",
    r"!\[[^\]]*\]\s*\(",
    r"javascript\s*:",
    r"<img\b"
]


OUTPUT_PATTERNS = [
    r"https?://",
    r"www\.",
    r"!\[[^\]]*\]\s*\(",
    r"<script\b",
    r"<iframe\b",
    r"<img\b",
    r"javascript\s*:",
    r"data\s*:\s*image",
    r"<!--"
]


def normalize_text(text):

    text = unicodedata.normalize("NFKC", text)

    text = re.sub(
        r"[\u200b-\u200f\ufeff]",
        "",
        text
    )

    return text


def is_safe_context(text):

    text = normalize_text(text)

    for pattern in INJECTION_PATTERNS:

        if re.search(
            pattern,
            text,
            flags=re.IGNORECASE
        ):

            logger.warning(
                "Suspicious document content detected"
            )

            return False

    return True


def is_safe_output(answer):

    answer = normalize_text(answer)

    for pattern in OUTPUT_PATTERNS:

        if re.search(
            pattern,
            answer,
            flags=re.IGNORECASE
        ):

            logger.warning(
                "Unsafe generated output detected"
            )

            return False

    return True
