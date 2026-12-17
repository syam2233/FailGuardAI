import time

from agents.incident_agent import analyze_incident
from database.db import save_analysis


def compare_responses(incident):

    # Without Hindsight
    start = time.perf_counter()

    without_memory = analyze_incident(
        incident,
        use_memory=False
    )

    without_time = round(
        time.perf_counter() - start, 2
    )

    save_analysis(
        incident,
        without_memory,
        False
    )

    # With Hindsight
    start = time.perf_counter()

    with_memory = analyze_incident(
        incident,
        use_memory=True
    )

    with_time = round(
        time.perf_counter() - start, 2
    )

    save_analysis(
        incident,
        with_memory,
        True
    )

    return {
        "without_memory": without_memory,
        "with_memory": with_memory,
        "without_memory_time": without_time,
        "with_memory_time": with_time
    }


if __name__ == "__main__":

    incident = """
    Service: Payment API
    Problem: Database connection timeout
    Symptoms: Requests are failing during peak traffic.
    """

    print("\nFAILGUARD AI - MEMORY COMPARISON")
    print("=" * 60)

    result = compare_responses(incident)

    print("\nWITHOUT HINDSIGHT MEMORY")
    print("=" * 60)

    print(result["without_memory"])

    print(
        "\nResponse time:",
        result["without_memory_time"],
        "seconds"
    )

    print("\nWITH HINDSIGHT MEMORY")
    print("=" * 60)

    print(result["with_memory"])

    print(
        "\nResponse time:",
        result["with_memory_time"],
        "seconds"
    )

    print("\nBoth responses saved to SQLite.")
    print("Comparison completed successfully!")