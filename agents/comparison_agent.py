import time
import logging

from agents.incident_agent import analyze_incident
from database.db import save_analysis


def compare_responses(incident):

    incident = incident.strip()

    if not incident:
        raise ValueError("Incident details are required.")

    # Generate response without Hindsight
    start = time.perf_counter()

    without_memory = analyze_incident(
        incident,
        use_memory=False
    )

    without_time = round(
        time.perf_counter() - start, 2
    )

    # Generate response with Hindsight
    start = time.perf_counter()

    with_memory = analyze_incident(
        incident,
        use_memory=True
    )

    with_time = round(
        time.perf_counter() - start, 2
    )

    # Prepare comparison results
    result = {
        "without_memory": without_memory,
        "with_memory": with_memory,
        "without_memory_time": without_time,
        "with_memory_time": with_time
    }

    # Save history without blocking results on write errors
    history_saved = True

    for response, memory_used in [
        (without_memory, False),
        (with_memory, True)
    ]:
        try:
            save_analysis(
                incident,
                response,
                memory_used
            )

        except Exception:
            history_saved = False
            logging.exception(
                "Comparison history could not be saved"
            )

    result["history_saved"] = history_saved

    return result


if __name__ == "__main__":

    incident = (
        "Payment API database connection timeout. "
        "Restarting the application did not resolve the issue."
    )

    result = compare_responses(incident)

    print("\nWITHOUT HINDSIGHT\n")
    print(result["without_memory"])

    print("\nWITH HINDSIGHT\n")
    print(result["with_memory"])

    print(
        "\nWithout Memory:",
        result["without_memory_time"],
        "seconds"
    )

    print(
        "With Memory:",
        result["with_memory_time"],
        "seconds"
    )

    print("History saved:", result["history_saved"])
    print("Comparison completed successfully!")