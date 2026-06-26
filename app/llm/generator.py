from app.llm.groq_client import client


def generate_answer(
    question,
    contexts
):

    context_text = "\n\n".join(
        contexts
    )

    prompt = f"""
You are a financial analyst.

Answer ONLY from the context.

If the answer is not present,
say so.

Context:
{context_text}

Question:
{question}

Provide a concise answer.
"""

    response = (
        client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )
    )

    return (
        response
        .choices[0]
        .message.content
    )