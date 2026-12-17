import sqlite3
import json
from pathlib import Path


# ==========================================
# DATABASE CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "database" / "failguard.db"

DATA_PATH = BASE_DIR / "data" / "incidents.json"


# ==========================================
# DATABASE CONNECTION
# ==========================================

def get_connection():

    conn = sqlite3.connect(DB_PATH, timeout=30)

    conn.row_factory = sqlite3.Row

    conn.execute("PRAGMA foreign_keys = ON")

    return conn


# ==========================================
# INITIALIZE DATABASE
# ==========================================

def initialize_database():

    conn = get_connection()

    try:

        conn.executescript("""

            CREATE TABLE IF NOT EXISTS incidents (

                incident_id TEXT PRIMARY KEY,
                service TEXT NOT NULL,
                category TEXT NOT NULL,
                severity TEXT NOT NULL,
                problem TEXT NOT NULL,
                root_cause TEXT,
                failed_solution TEXT,
                successful_solution TEXT,
                resolution_time_minutes INTEGER,
                status TEXT DEFAULT 'Open',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

            );


            CREATE TABLE IF NOT EXISTS feedback (

                feedback_id INTEGER PRIMARY KEY AUTOINCREMENT,
                incident_id TEXT NOT NULL,
                attempted_solution TEXT NOT NULL,
                outcome TEXT NOT NULL,
                engineer_feedback TEXT,
                memory_synced INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (incident_id)
                REFERENCES incidents(incident_id)

            );


            CREATE TABLE IF NOT EXISTS analysis_history (

                analysis_id INTEGER PRIMARY KEY AUTOINCREMENT,
                incident_description TEXT NOT NULL,
                ai_response TEXT NOT NULL,
                memory_used INTEGER NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

            );


            CREATE INDEX IF NOT EXISTS idx_incident_status
            ON incidents(status);

            CREATE INDEX IF NOT EXISTS idx_incident_category
            ON incidents(category);

            CREATE INDEX IF NOT EXISTS idx_feedback_incident
            ON feedback(incident_id);

        """)

        conn.commit()

    finally:

        conn.close()


# ==========================================
# IMPORT HISTORICAL INCIDENTS
# ==========================================

def import_incidents():

    with open(DATA_PATH, "r", encoding="utf-8") as file:

        incidents = json.load(file)

    conn = get_connection()

    try:

        for incident in incidents:

            conn.execute("""

                INSERT OR IGNORE INTO incidents (

                    incident_id,
                    service,
                    category,
                    severity,
                    problem,
                    root_cause,
                    failed_solution,
                    successful_solution,
                    resolution_time_minutes,
                    status

                )

                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)

            """, (

                incident["incident_id"],
                incident["service"],
                incident["category"],
                incident["severity"],
                incident["problem"],
                incident.get("root_cause"),
                incident.get("failed_solution"),
                incident.get("successful_solution"),
                incident.get("resolution_time_minutes"),
                incident.get("status", "Open")

            ))

        conn.commit()

    except Exception:

        conn.rollback()
        raise

    finally:

        conn.close()


# ==========================================
# GET ALL INCIDENTS
# ==========================================

def get_incidents():

    conn = get_connection()

    try:

        results = conn.execute("""

            SELECT *
            FROM incidents

            ORDER BY CAST(
                SUBSTR(incident_id, 5) AS INTEGER
            )

        """).fetchall()

        return [dict(row) for row in results]

    finally:

        conn.close()


# ==========================================
# SAVE AI ANALYSIS
# ==========================================

def save_analysis(incident, response, memory_used):

    conn = get_connection()

    try:

        cursor = conn.execute("""

            INSERT INTO analysis_history (

                incident_description,
                ai_response,
                memory_used

            )

            VALUES (?, ?, ?)

        """, (

            incident,
            response,
            int(memory_used)

        ))

        conn.commit()

        return cursor.lastrowid

    finally:

        conn.close()


# ==========================================
# DATABASE SUMMARY
# ==========================================

def database_summary():

    conn = get_connection()

    try:

        result = conn.execute("""

            SELECT

                COUNT(*) AS total_incidents,

                COALESCE(SUM(
                    CASE
                        WHEN status = 'Resolved'
                        THEN 1
                        ELSE 0
                    END
                ), 0) AS resolved_incidents,

                COALESCE(SUM(
                    CASE
                        WHEN status = 'Open'
                        THEN 1
                        ELSE 0
                    END
                ), 0) AS open_incidents,

                COALESCE(SUM(
                    CASE
                        WHEN status = 'In Progress'
                        THEN 1
                        ELSE 0
                    END
                ), 0) AS in_progress_incidents,

                COALESCE(ROUND(AVG(
                    CASE
                        WHEN status = 'Resolved'
                        THEN resolution_time_minutes
                    END
                ), 2), 0) AS avg_resolution_time

            FROM incidents

        """).fetchone()

        return dict(result)

    finally:

        conn.close()


# ==========================================
# REGISTER NEW INCIDENT
# ==========================================

def register_incident(service, category, severity, problem):

    service = service.strip()
    category = category.strip()
    severity = severity.strip()
    problem = problem.strip()

    if not all([service, category, severity, problem]):

        raise ValueError("All fields are required.")

    valid_categories = [

        "Network",
        "Database",
        "Authentication",
        "Security",
        "Performance",
        "Deployment",
        "Infrastructure",
        "Storage",
        "Application",
        "Memory",
        "Configuration",
        "Hardware",
        "Other"

    ]

    if category not in valid_categories:

        raise ValueError("Invalid incident category.")

    if severity not in ["Low", "Medium", "High", "Critical"]:

        raise ValueError("Invalid severity.")

    conn = get_connection()

    try:

        conn.execute("BEGIN IMMEDIATE")

        result = conn.execute("""

            SELECT COALESCE(

                MAX(
                    CAST(SUBSTR(incident_id, 5) AS INTEGER)
                ),

                0

            ) AS max_id

            FROM incidents

            WHERE incident_id LIKE 'INC-%'

        """).fetchone()

        next_id = result["max_id"] + 1

        incident_id = f"INC-{next_id:03d}"

        conn.execute("""

            INSERT INTO incidents (

                incident_id,
                service,
                category,
                severity,
                problem,
                status

            )

            VALUES (?, ?, ?, ?, ?, ?)

        """, (

            incident_id,
            service,
            category,
            severity,
            problem,
            "Open"

        ))

        conn.commit()

        return incident_id

    except Exception:

        conn.rollback()
        raise

    finally:

        conn.close()


# ==========================================
# GET SINGLE INCIDENT
# ==========================================

def get_incident_by_id(incident_id):

    conn = get_connection()

    try:

        result = conn.execute("""

            SELECT *
            FROM incidents
            WHERE incident_id = ?

        """, (incident_id,)).fetchone()

        return dict(result) if result else None

    finally:

        conn.close()


# ==========================================
# GET ACTIVE INCIDENTS
# ==========================================

def get_active_incidents():

    conn = get_connection()

    try:

        results = conn.execute("""

            SELECT *
            FROM incidents

            WHERE status IN ('Open', 'In Progress')

            ORDER BY created_at DESC

        """).fetchall()

        return [dict(row) for row in results]

    finally:

        conn.close()


# ==========================================
# START INCIDENT INVESTIGATION
# ==========================================

def start_incident_investigation(incident_id):

    conn = get_connection()

    try:

        result = conn.execute("""

            UPDATE incidents

            SET status = 'In Progress'

            WHERE incident_id = ?

            AND status = 'Open'

        """, (incident_id,))

        conn.commit()

        return result.rowcount == 1

    except Exception:

        conn.rollback()
        raise

    finally:

        conn.close()


# ==========================================
# RESOLVE INCIDENT
# ==========================================

def resolve_incident(

    incident_id,
    root_cause,
    successful_solution,
    resolution_time_minutes,
    failed_solution=""

):

    root_cause = root_cause.strip()

    successful_solution = successful_solution.strip()

    failed_solution = failed_solution.strip()

    if not root_cause or not successful_solution:

        raise ValueError(
            "Root cause and successful solution are required."
        )

    if (
        type(resolution_time_minutes) is not int
        or resolution_time_minutes <= 0
    ):

        raise ValueError(
            "Resolution time must be a positive integer."
        )

    conn = get_connection()

    try:

        result = conn.execute("""

            UPDATE incidents

            SET

                root_cause = ?,
                failed_solution = ?,
                successful_solution = ?,
                resolution_time_minutes = ?,
                status = 'Resolved'

            WHERE incident_id = ?

            AND status IN ('Open', 'In Progress')

        """, (

            root_cause,
            failed_solution,
            successful_solution,
            resolution_time_minutes,
            incident_id

        ))

        conn.commit()

        return result.rowcount == 1

    except Exception:

        conn.rollback()
        raise

    finally:

        conn.close()


# ==========================================
# GET ANALYSIS HISTORY
# ==========================================

def get_analysis_history():

    conn = get_connection()

    try:

        results = conn.execute("""

            SELECT *
            FROM analysis_history

            ORDER BY analysis_id DESC

        """).fetchall()

        return [dict(row) for row in results]

    finally:

        conn.close()


# ==========================================
# MAIN DATABASE SETUP
# ==========================================

if __name__ == "__main__":

    print("\nFAILGUARD AI - DATABASE SETUP")

    print("=" * 50)

    initialize_database()

    print("Database tables created successfully!")

    import_incidents()

    print("Incident dataset imported successfully!")

    summary = database_summary()

    print("\nDatabase Summary:")

    for key, value in summary.items():

        print(f"{key}: {value}")

    print("\nDatabase setup completed!")