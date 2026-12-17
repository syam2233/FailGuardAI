import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

MODEL = os.getenv(
    "GROQ_MODEL",
    "openai/gpt-oss-120b"
)


def generate_response(prompt):

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are FailGuard AI, an intelligent "
                    "enterprise incident response assistant. "
                    "Analyze software failures and recommend "
                    "safe, practical solutions."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.2,
        max_completion_tokens=4096
    )

    return response.choices[0].message.content


if __name__ == "__main__":

    result = generate_response(
        "What is a database connection timeout? "
        "Explain its possible causes and solutions briefly."
    )

    print("\nGroq API Response:\n")
    print(result)