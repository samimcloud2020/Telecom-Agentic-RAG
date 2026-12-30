import re


GREETINGS = {
    "hi",
    "hello",
    "hey",
    "good morning",
    "good evening",
    "good afternoon",
    "namaste",
    "नमस्ते"
}

THANKS = {
    "thanks",
    "thank you",
    "धन्यवाद"
}

UNCLEAR = {
    "",
    "help",
    "problem",
    "issue",
    "support",
    "please help"
}


def classify_intent(query):

    text = query.lower().strip()

    text = re.sub(r"[!?.,।]+$", "", text).strip()

    if text in GREETINGS:
        return "greeting"

    if text in THANKS:
        return "thanks"

    if text in UNCLEAR:
        return "clarify"

    return "knowledge"
