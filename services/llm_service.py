import os
import logging

from dotenv import load_dotenv
from groq import Groq
from google import genai
from google.genai import types

load_dotenv()

logger = logging.getLogger(__name__)

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

GROQ_MODEL = os.getenv(
    "GROQ_MODEL",
    "openai/gpt-oss-120b"
)

GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-2.5-flash"
)

SYSTEM_PROMPT = (
    "You are FailGuard AI, an intelligent "
    "enterprise incident response assistant. "
    "Analyze software failures and recommend "
    "safe, practical solutions."
)


# ==========================================
# PRIMARY PROVIDER - GROQ
# ==========================================

def generate_groq_response(prompt):

    if not GROQ_API_KEY:
        raise RuntimeError("Groq API key missing")

    client = Groq(
        api_key=GROQ_API_KEY,
        timeout=30.0,
        max_retries=1
    )

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.2,
        max_completion_tokens=4096
    )

    result = response.choices[0].message.content

    if not result or not result.strip():
        raise RuntimeError("Empty Groq response")

    return result


# ==========================================
# BACKUP PROVIDER - GEMINI
# ==========================================

def generate_gemini_response(prompt):

    if not GEMINI_API_KEY:
        raise RuntimeError("Gemini API key missing")

    client = genai.Client(
        api_key=GEMINI_API_KEY,
        http_options=types.HttpOptions(
            timeout=30000
        )
    )

    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            temperature=0.2,
            max_output_tokens=4096
        )
    )

    result = response.text

    if not result or not result.strip():
        raise RuntimeError("Empty Gemini response")

    return result


# ==========================================
# AUTOMATIC API FAILOVER
# ==========================================

def generate_response(prompt):

    if not isinstance(prompt, str) or not prompt.strip():
        raise ValueError("Prompt cannot be empty")

    # First attempt: Groq
    try:

        result = generate_groq_response(prompt)

        print("[FailGuard AI] Provider: Groq")

        return result

    except Exception as error:

        logger.warning(
            "Groq failed: %s",
            type(error).__name__
        )

        print(
            "[FailGuard AI] Switching to Gemini..."
        )

    # Second attempt: Gemini
    try:

        result = generate_gemini_response(prompt)

        print("[FailGuard AI] Provider: Gemini")

        return result

    except Exception as error:

        logger.error(
            "Gemini failed: %s",
            type(error).__name__
        )

    # Both providers unavailable
    raise RuntimeError(
        "Both AI providers are currently unavailable. "
        "Please try again later."
    ) from None


# ==========================================
# LOCAL TEST
# ==========================================

if __name__ == "__main__":

    result = generate_response(
        "What is a database connection timeout? "
        "Explain its causes and solutions briefly."
    )

    print("\nFailGuard AI Response:\n")
    print(result)