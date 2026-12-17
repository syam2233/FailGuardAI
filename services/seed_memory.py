from database.db import get_incidents
from services.memory_service import retain_memory
from pathlib import Path
import json

SYNC_FILE = (
    Path(__file__).resolve().parent.parent
    / "data" / "memory_sync.json"
)


def load_synced_ids():

    if SYNC_FILE.exists():
        return set(json.loads(
            SYNC_FILE.read_text(encoding="utf-8")
        ))

    return set()


def seed_memory():

    incidents = get_incidents()
    synced_ids = load_synced_ids()

    success = 0
    failed = 0
    skipped = 0

    print("\nFAILGUARD AI - MEMORY INGESTION")
    print("=" * 50)

    for incident in incidents:

        incident_id = incident["incident_id"]

        if incident_id in synced_ids:
            print(f"{incident_id}: Already synced")
            skipped += 1
            continue

        memory = f"""
        Source: Synthetic enterprise incident dataset
        Incident ID: {incident_id}
        Service: {incident['service']}
        Category: {incident['category']}
        Severity: {incident['severity']}
        Problem: {incident['problem']}
        Root Cause: {incident['root_cause']}
        Failed Solution: {incident['failed_solution']}
        Successful Solution: {incident['successful_solution']}
        Resolution Time: {incident['resolution_time_minutes']} minutes
        Status: {incident['status']}
        """

        try:

            retain_memory(memory)

            synced_ids.add(incident_id)

            SYNC_FILE.write_text(
                json.dumps(sorted(synced_ids), indent=4),
                encoding="utf-8"
            )

            success += 1

            print(
                f"{incident_id} | "
                f"{incident['service']} | SYNCED"
            )

        except Exception as error:

            failed += 1
            print(
                f"{incident_id} | FAILED | "
                f"{type(error).__name__}"
            )

    print("\nMEMORY INGESTION SUMMARY")
    print("=" * 50)
    print("Total incidents:", len(incidents))
    print("Successfully synced:", success)
    print("Already synced:", skipped)
    print("Failed:", failed)


if __name__ == "__main__":
    seed_memory()