from database.db import (
    register_incident,
    get_incident_by_id,
    get_active_incidents,
    start_incident_investigation,
    resolve_incident,
    save_analysis
)

from agents.incident_agent import analyze_incident
from services.memory_service import retain_memory


# ==========================================
# CREATE NEW INCIDENT
# ==========================================

def create_incident(service, category, severity, problem):

    incident_id = register_incident(
        service=service,
        category=category,
        severity=severity,
        problem=problem
    )

    return {
        "success": True,
        "incident_id": incident_id,
        "status": "Open",
        "message": "Incident registered successfully."
    }


# ==========================================
# ANALYZE REGISTERED INCIDENT
# ==========================================

def analyze_registered_incident(
    incident_id,
    use_memory=True
):

    incident = get_incident_by_id(incident_id)

    if incident is None:
        raise ValueError("Incident not found.")

    description = f"""
Incident ID: {incident['incident_id']}
Service: {incident['service']}
Category: {incident['category']}
Severity: {incident['severity']}
Problem: {incident['problem']}
Current Status: {incident['status']}
"""

    response = analyze_incident(
        description,
        use_memory=use_memory
    )

    analysis_id = save_analysis(
        description,
        response,
        use_memory
    )

    return {
        "incident_id": incident_id,
        "analysis_id": analysis_id,
        "response": response,
        "memory_used": use_memory
    }


# ==========================================
# GET UNRESOLVED INCIDENTS
# ==========================================

def list_active_incidents():

    return get_active_incidents()


# ==========================================
# START INVESTIGATION
# ==========================================

def begin_investigation(incident_id):

    updated = start_incident_investigation(
        incident_id
    )

    return {
        "success": updated,
        "incident_id": incident_id,
        "message": (
            "Investigation started successfully."
            if updated
            else "Incident not found or not in Open status."
        )
    }


# ==========================================
# RESOLVE AND LEARN
# ==========================================

def resolve_and_learn(
    incident_id,
    root_cause,
    successful_solution,
    resolution_time_minutes,
    failed_solution=""
):

    incident = get_incident_by_id(incident_id)

    if incident is None:
        raise ValueError("Incident not found.")

    if incident["status"] == "Resolved":
        raise ValueError("Incident is already resolved.")

    resolved = resolve_incident(
        incident_id=incident_id,
        root_cause=root_cause,
        successful_solution=successful_solution,
        resolution_time_minutes=resolution_time_minutes,
        failed_solution=failed_solution
    )

    if not resolved:
        return {
            "success": False,
            "incident_id": incident_id,
            "memory_synced": False,
            "message": "Unable to resolve incident."
        }

    # Retrieve updated incident details

    incident = get_incident_by_id(incident_id)

    # Prepare engineer-reported experience

    memory_content = f"""
Source: Engineer-reported incident resolution

Incident ID: {incident['incident_id']}
Service: {incident['service']}
Category: {incident['category']}
Severity: {incident['severity']}

Problem:
{incident['problem']}

Reported Root Cause:
{incident['root_cause']}

Previously Failed Solution:
{incident['failed_solution'] or 'None reported'}

Successful Solution:
{incident['successful_solution']}

Resolution Time:
{incident['resolution_time_minutes']} minutes

Final Status:
Resolved

Learning:
Use this reported experience when analyzing
similar future incidents. Verify relevance
before recommending the same solution.
"""

    # Store experience in Hindsight

    try:

        retain_memory(memory_content)

        return {
            "success": True,
            "incident_id": incident_id,
            "status": "Resolved",
            "memory_synced": True,
            "message": (
                "Incident resolved and experience "
                "stored in Hindsight successfully."
            )
        }

    except Exception as error:

        return {
            "success": True,
            "incident_id": incident_id,
            "status": "Resolved",
            "memory_synced": False,
            "message": (
                "Incident resolved in SQLite, "
                "but Hindsight synchronization failed."
            ),
            "error": type(error).__name__
        }


# ==========================================
# SERVICE VALIDATION
# ==========================================

if __name__ == "__main__":

    print("\nFAILGUARD AI - INCIDENT SERVICE")
    print("=" * 50)

    incidents = list_active_incidents()

    print("Incident service loaded successfully!")
    print("Active incidents:", len(incidents))

    print("\nAvailable functionalities:")

    print("1. New Incident Registration")
    print("2. Registered Incident Analysis")
    print("3. Incident Investigation")
    print("4. Incident Resolution")
    print("5. Hindsight Continuous Learning")

    print("\nINCIDENT SERVICE READY")