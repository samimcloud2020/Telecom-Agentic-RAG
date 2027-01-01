from llm.client import generate_response


REWRITE_PROMPT = """
You are a search query rewriting assistant for
a BSNL FTTH technical support knowledge base.

Rules:
1. Rewrite the question for document retrieval.
2. Preserve the original meaning.
3. Preserve important numbers and technical terms.
4. Do not invent technical details or customer data.
5. Do not answer the question.
6. Do not change unrelated questions into FTTH questions.
7. Return only the rewritten search query.
8. Keep the query under 40 words.
"""


def rewrite_query(query):

    rewritten = generate_response(
        user_prompt=query,
        system_prompt=REWRITE_PROMPT,
        temperature=0.0,
        max_tokens=100
    )

    rewritten = rewritten.strip().strip('"')

    if not rewritten or len(rewritten) > 400:
        return query

    return rewritten
