from database.db import get_connection
from services.memory_service import retain_memory


def submit_feedback(
    incident_id,
    attempted_solution,
    outcome,
    engineer_feedback
):

    if outcome not in ("Success", "Failed", "Partial"):
        raise ValueError("Invalid outcome")

    conn = get_connection()

    try:
        incident = conn.execute("""
            SELECT * FROM incidents
            WHERE incident_id = ?
        """, (incident_id,)).fetchone()

        if incident is None:
            raise ValueError("Incident not found")

        cursor = conn.execute("""
            INSERT INTO feedback (
                incident_id,
                attempted_solution,
                outcome,
                engineer_feedback,
                memory_synced
            )
            VALUES (?, ?, ?, ?, 0)
        """, (
            incident_id,
            attempted_solution,
            outcome,
            engineer_feedback
        ))

        feedback_id = cursor.lastrowid
        conn.commit()

        memory = f"""
        Source: Engineer feedback
        Feedback ID: {feedback_id}
        Incident ID: {incident_id}
        Service: {incident['service']}
        Problem: {incident['problem']}
        Attempted Solution: {attempted_solution}
        Outcome: {outcome}
        Engineer Feedback: {engineer_feedback}
        """

        try:
            retain_memory(memory)

            conn.execute("""
                UPDATE feedback
                SET memory_synced = 1
                WHERE feedback_id = ?
            """, (feedback_id,))

            conn.commit()

            return {
                "feedback_id": feedback_id,
                "saved": True,
                "memory_synced": True
            }

        except Exception as error:

            return {
                "feedback_id": feedback_id,
                "saved": True,
                "memory_synced": False,
                "error": type(error).__name__
            }

    finally:
        conn.close()


def get_feedback():

    conn = get_connection()

    try:
        rows = conn.execute("""
            SELECT
                f.*,
                i.service,
                i.problem
            FROM feedback f
            JOIN incidents i
                ON f.incident_id = i.incident_id
            ORDER BY f.feedback_id DESC
        """).fetchall()

        return [dict(row) for row in rows]

    finally:
        conn.close()