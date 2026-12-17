import os
import re
from dotenv import load_dotenv
from hindsight_client import Hindsight

load_dotenv()


# ==========================================
# CONFIGURATION
# ==========================================

BANK_ID = os.getenv(
    "HINDSIGHT_BANK_ID",
    "failguard-ai"
)


# ==========================================
# CREATE HINDSIGHT CLIENT
# ==========================================

def create_client():

    return Hindsight(
        base_url=os.getenv("HINDSIGHT_BASE_URL"),
        api_key=os.getenv("HINDSIGHT_API_KEY")
    )


# ==========================================
# STORE INCIDENT EXPERIENCE
# ==========================================

def retain_memory(content):

    if not isinstance(content, str) or not content.strip():

        raise ValueError("Memory content cannot be empty.")

    with create_client() as client:

        return client.retain(
            bank_id=BANK_ID,
            content=content.strip()
        )


# ==========================================
# EXTRACT INCIDENT REFERENCES
# ==========================================

def extract_incident_ids(text):

    incident_ids = re.findall(
        r"\bINC-\d+\b",
        text,
        flags=re.IGNORECASE
    )

    return sorted(
        set(item.upper() for item in incident_ids)
    )


# ==========================================
# STRUCTURED MEMORY RETRIEVAL
# ==========================================

def recall_structured_memory(query):

    if not isinstance(query, str) or not query.strip():

        raise ValueError("Memory query cannot be empty.")

    with create_client() as client:

        response = client.recall(
            bank_id=BANK_ID,
            query=query.strip()
        )

        memories = []

        seen_memories = set()

        for item in response.results or []:

            text = getattr(item, "text", None)

            if not isinstance(text, str):
                continue

            text = text.strip()

            if not text:
                continue

            # Normalize text for duplicate detection

            normalized_text = " ".join(
                text.lower().split()
            )

            if normalized_text in seen_memories:
                continue

            seen_memories.add(normalized_text)

            memories.append({

                "memory_number": len(memories) + 1,

                "text": text,

                "incident_ids": extract_incident_ids(text)

            })

        return memories


# ==========================================
# FORMAT MEMORIES FOR AI
# ==========================================

def format_memories(memories):

    if not memories:

        return "No relevant memories found."

    formatted_memories = []

    for number, memory in enumerate(memories, start=1):

        incident_ids = memory.get(
            "incident_ids",
            []
        )

        references = (
            ", ".join(incident_ids)
            if incident_ids
            else "No explicit incident ID"
        )

        formatted_memories.append(

            f"--- MEMORY {number} ---\n"

            f"Incident References: {references}\n"

            f"Historical Evidence:\n"

            f"{memory['text']}\n"

            f"--- END MEMORY {number} ---"

        )

    return "\n\n".join(formatted_memories)


# ==========================================
# BACKWARD-COMPATIBLE MEMORY RETRIEVAL
# ==========================================

def recall_memory(query):

    memories = recall_structured_memory(query)

    return format_memories(memories)


# ==========================================
# GENERATE HISTORICAL INSIGHTS
# ==========================================

def reflect_memory(query):

    if not isinstance(query, str) or not query.strip():

        raise ValueError("Reflection query cannot be empty.")

    with create_client() as client:

        response = client.reflect(
            bank_id=BANK_ID,
            query=query.strip()
        )

        return response.text