import json
import random
import shutil

from pathlib import Path
from collections import Counter

random.seed(42)

DATA_DIR = Path(__file__).resolve().parent
DATA_FILE = DATA_DIR / "incidents.json"
BACKUP_FILE = DATA_DIR / "incidents_backup.json"

TARGET = 200

# Format:
# Category, Service, Problem, Root Cause,
# Failed Solution, Successful Solution, Severity

scenarios = [

    # NETWORK

    (
        "Network", "Office Network",
        "Frequent internet disconnections and packet loss",
        "Faulty network switch port",
        "Restarting employee computers",
        "Replacing faulty switch port and validating connectivity",
        "High"
    ),
    (
        "Network", "DNS Service",
        "Domain names are not resolving",
        "Incorrect DNS configuration",
        "Restarting web application",
        "Correcting DNS records and validating resolution",
        "High"
    ),
    (
        "Network", "VPN Service",
        "Remote employees cannot connect to VPN",
        "Expired VPN certificate",
        "Reinstalling client application",
        "Renewing VPN certificate and validating authentication",
        "High"
    ),
    (
        "Network", "Corporate WiFi",
        "Slow wireless connectivity",
        "Wireless channel interference",
        "Increasing internet bandwidth",
        "Optimizing wireless channel allocation",
        "Medium"
    ),

    # DATABASE

    (
        "Database", "Customer Database",
        "Database queries are timing out",
        "Long running transactions holding locks",
        "Increasing query timeout",
        "Optimizing transactions and resolving lock contention",
        "High"
    ),
    (
        "Database", "Reporting Database",
        "Reports take too long to load",
        "Missing database indexes",
        "Restarting reporting application",
        "Creating appropriate indexes and optimizing queries",
        "Medium"
    ),
    (
        "Database", "Replication Service",
        "Database replica is falling behind",
        "Replication workload exceeds available resources",
        "Restarting frontend service",
        "Optimizing replication workload and resource allocation",
        "High"
    ),
    (
        "Database", "Transaction Database",
        "Database connections are exhausted",
        "Application connection leak",
        "Increasing request timeout",
        "Closing unused connections and fixing connection lifecycle",
        "Critical"
    ),

    # AUTHENTICATION

    (
        "Authentication", "Login Service",
        "Valid users cannot log in",
        "Expired authentication certificate",
        "Clearing browser cache",
        "Renewing certificate and validating token signatures",
        "High"
    ),
    (
        "Authentication", "SSO Service",
        "Single sign-on authentication fails",
        "Incorrect identity provider configuration",
        "Resetting user passwords",
        "Correcting identity provider configuration",
        "High"
    ),
    (
        "Authentication", "MFA Service",
        "One-time passwords are rejected",
        "Server clock synchronization failure",
        "Reinstalling authentication application",
        "Synchronizing server clocks and validating OTP",
        "Medium"
    ),
    (
        "Authentication", "Session Service",
        "Users are repeatedly logged out",
        "Incorrect session expiration configuration",
        "Restarting user browsers",
        "Correcting session expiration settings",
        "Medium"
    ),

    # SECURITY

    (
        "Security", "Web Gateway",
        "Large number of suspicious login requests",
        "Automated credential stuffing activity",
        "Restarting web server",
        "Applying rate limits and enforcing MFA",
        "Critical"
    ),
    (
        "Security", "Endpoint Service",
        "Unexpected processes detected on employee systems",
        "Malicious software infection",
        "Closing visible applications",
        "Isolating affected endpoints and performing approved remediation",
        "Critical"
    ),
    (
        "Security", "Cloud Access Service",
        "Unauthorized cloud access detected",
        "Compromised access credentials",
        "Restarting cloud instances",
        "Revoking exposed credentials and reviewing access logs",
        "Critical"
    ),
    (
        "Security", "Web Application",
        "Suspicious database query activity detected",
        "Unsafe handling of user input",
        "Increasing server capacity",
        "Using parameterized queries and validating inputs",
        "High"
    ),

    # PERFORMANCE

    (
        "Performance", "Product API",
        "API response time increased significantly",
        "Inefficient database queries",
        "Increasing HTTP timeout",
        "Optimizing queries and introducing appropriate caching",
        "High"
    ),
    (
        "Performance", "E-commerce Website",
        "Website becomes slow during peak traffic",
        "Insufficient application capacity",
        "Clearing browser cache",
        "Optimizing workload and configuring autoscaling",
        "High"
    ),
    (
        "Performance", "Analytics Service",
        "Analytics processing takes several hours",
        "Inefficient batch processing",
        "Restarting analytics dashboard",
        "Optimizing batch operations and partitioning workloads",
        "Medium"
    ),
    (
        "Performance", "Search API",
        "Search requests have high latency",
        "Unoptimized search queries",
        "Increasing request timeout",
        "Optimizing search queries and index configuration",
        "Medium"
    ),

    # DEPLOYMENT

    (
        "Deployment", "CI/CD Pipeline",
        "Build fails after dependency update",
        "Incompatible dependency versions",
        "Repeatedly rerunning the build",
        "Pinning compatible dependencies and validating builds",
        "High"
    ),
    (
        "Deployment", "Production Application",
        "Application fails after a new release",
        "Incompatible database schema migration",
        "Repeated application restarts",
        "Executing approved rollback and correcting migration compatibility",
        "Critical"
    ),
    (
        "Deployment", "Container Registry",
        "New container image cannot be deployed",
        "Incorrect registry permissions",
        "Rebuilding the same container image",
        "Correcting registry access permissions",
        "High"
    ),
    (
        "Deployment", "Release Pipeline",
        "Deployment fails during environment setup",
        "Missing environment variables",
        "Increasing deployment timeout",
        "Validating required environment configuration",
        "High"
    ),

    # INFRASTRUCTURE

    (
        "Infrastructure", "Kubernetes Cluster",
        "Pods repeatedly enter CrashLoopBackOff",
        "Incorrect container startup configuration",
        "Repeatedly deleting pods",
        "Correcting startup configuration and validating container health",
        "Critical"
    ),
    (
        "Infrastructure", "Cloud Compute",
        "Virtual machines become unavailable",
        "Resource exhaustion on compute instances",
        "Restarting frontend application",
        "Redistributing workloads and adjusting compute capacity",
        "High"
    ),
    (
        "Infrastructure", "Load Balancer",
        "Users receive intermittent HTTP 503 errors",
        "Incorrect backend health check configuration",
        "Increasing browser timeout",
        "Correcting health checks and validating backend availability",
        "High"
    ),
    (
        "Infrastructure", "Monitoring Service",
        "Infrastructure alerts are not generated",
        "Monitoring agent configuration failure",
        "Restarting unrelated services",
        "Correcting monitoring agent configuration",
        "Medium"
    ),

    # STORAGE

    (
        "Storage", "Backup Service",
        "Scheduled database backups are failing",
        "Insufficient available disk space",
        "Repeatedly restarting backup jobs",
        "Reclaiming approved storage space and validating backups",
        "High"
    ),
    (
        "Storage", "Object Storage",
        "Application cannot upload files",
        "Incorrect storage access permissions",
        "Increasing upload file size limit",
        "Correcting storage permissions and validating uploads",
        "High"
    ),
    (
        "Storage", "File Server",
        "Shared files cannot be accessed",
        "Incorrect file system permissions",
        "Restarting employee computers",
        "Restoring approved access permissions",
        "Medium"
    ),
    (
        "Storage", "Archive Service",
        "Archive processing stops unexpectedly",
        "Storage capacity limit reached",
        "Increasing application timeout",
        "Expanding storage capacity and applying retention policies",
        "Medium"
    ),

    # APPLICATION

    (
        "Application", "Customer Portal",
        "Application returns HTTP 500 errors",
        "Unhandled application exception",
        "Refreshing browser repeatedly",
        "Correcting exception handling and validating application logic",
        "High"
    ),
    (
        "Application", "Third Party API",
        "Application receives HTTP 429 errors",
        "External API rate limit exceeded",
        "Immediately retrying every failed request",
        "Implementing exponential backoff and request throttling",
        "High"
    ),
    (
        "Application", "Order Processing",
        "Duplicate orders are being created",
        "Missing request idempotency",
        "Increasing server resources",
        "Implementing idempotency keys and duplicate validation",
        "High"
    ),
    (
        "Application", "Message Queue",
        "Background tasks are not completing",
        "Worker configuration mismatch",
        "Restarting frontend application",
        "Correcting worker configuration and validating queue processing",
        "High"
    ),

    # MEMORY

    (
        "Memory", "Inventory Application",
        "Memory usage increases until application crashes",
        "Unbounded in-memory cache",
        "Increasing available memory",
        "Implementing cache size limits and expiration policies",
        "High"
    ),
    (
        "Memory", "Data Processing Service",
        "Large data processing jobs crash",
        "Entire dataset loaded into memory",
        "Repeatedly restarting processing jobs",
        "Processing data in smaller batches",
        "High"
    ),
    (
        "Memory", "Java Application",
        "Application experiences frequent memory errors",
        "Unreleased object references",
        "Increasing heap size without investigation",
        "Identifying and fixing object retention issues",
        "High"
    ),
    (
        "Memory", "Container Service",
        "Containers terminate with out-of-memory errors",
        "Workload exceeds configured memory limit",
        "Repeatedly restarting containers",
        "Optimizing memory usage and configuring appropriate limits",
        "High"
    ),

    # CONFIGURATION

    (
        "Configuration", "Email Service",
        "Email notifications are not delivered",
        "Incorrect SMTP server settings",
        "Restarting notification service",
        "Correcting SMTP settings and validating email delivery",
        "Medium"
    ),
    (
        "Configuration", "API Gateway",
        "Frontend requests are blocked",
        "Incorrect CORS configuration",
        "Clearing browser cache",
        "Correcting allowed origins and validating requests",
        "High"
    ),
    (
        "Configuration", "Web Server",
        "Browser displays certificate expiration warnings",
        "Expired TLS certificate",
        "Restarting web server",
        "Renewing TLS certificate and validating secure connections",
        "High"
    ),
    (
        "Configuration", "Scheduler Service",
        "Scheduled jobs execute at incorrect times",
        "Incorrect timezone configuration",
        "Restarting scheduled jobs",
        "Correcting timezone and validating scheduling rules",
        "Medium"
    ),

    # HARDWARE

    (
        "Hardware", "Physical Server",
        "Server shuts down unexpectedly",
        "CPU overheating due to cooling failure",
        "Reinstalling application software",
        "Repairing cooling system and validating temperatures",
        "Critical"
    ),
    (
        "Hardware", "Storage Server",
        "Frequent disk read and write errors",
        "Failing physical disk",
        "Restarting operating system",
        "Replacing failing disk using approved recovery procedure",
        "High"
    ),
    (
        "Hardware", "Power Infrastructure",
        "Servers lose power during electricity interruptions",
        "Faulty UPS battery",
        "Restarting servers after each interruption",
        "Replacing UPS battery and validating backup power",
        "Critical"
    ),
    (
        "Hardware", "Network Equipment",
        "Network switch becomes intermittently unavailable",
        "Failing switch power supply",
        "Restarting connected computers",
        "Replacing faulty power supply and validating switch operation",
        "High"
    )
]


# ==========================================
# LOAD EXISTING INCIDENTS
# ==========================================

with open(DATA_FILE, "r", encoding="utf-8") as file:
    incidents = json.load(file)

original_count = len(incidents)

if original_count >= TARGET:
    print("Dataset already contains 200 or more incidents.")
    raise SystemExit(0)

# Preserve the original dataset
if not BACKUP_FILE.exists():
    shutil.copy2(DATA_FILE, BACKUP_FILE)

existing_ids = {
    item["incident_id"] for item in incidents
}

next_id = max(
    int(item["incident_id"].split("-")[-1])
    for item in incidents
) + 1


# ==========================================
# SCENARIO VARIATIONS
# ==========================================

variations = [
    ("Production", "Issue reported during peak business hours"),
    ("Staging", "Issue detected during integration testing"),
    ("Regional", "Issue affecting a regional service instance"),
    ("Enterprise", "Issue reported during routine operations")
]

candidates = []

for environment, context in variations:

    for scenario in scenarios:

        (
            category,
            service,
            problem,
            root_cause,
            failed_solution,
            successful_solution,
            severity
        ) = scenario

        candidates.append({
            "service": f"{service} - {environment}",
            "category": category,
            "severity": severity,
            "problem": f"{problem}. {context}.",
            "root_cause": root_cause,
            "failed_solution": failed_solution,
            "successful_solution": successful_solution,
            "resolution_time_minutes": random.randint(15, 180),
            "status": "Resolved"
        })


# ==========================================
# GENERATE ADDITIONAL INCIDENTS
# ==========================================

existing_problems = {
    (item["service"], item["problem"])
    for item in incidents
}

for candidate in candidates:

    if len(incidents) >= TARGET:
        break

    signature = (
        candidate["service"],
        candidate["problem"]
    )

    if signature in existing_problems:
        continue

    incident_id = f"INC-{next_id:03d}"

    while incident_id in existing_ids:
        next_id += 1
        incident_id = f"INC-{next_id:03d}"

    record = {
        "incident_id": incident_id,
        **candidate
    }

    incidents.append(record)

    existing_ids.add(incident_id)
    existing_problems.add(signature)

    next_id += 1


# ==========================================
# VALIDATE AND SAVE
# ==========================================

assert len(incidents) == TARGET, "Target count not reached"

assert len({
    item["incident_id"] for item in incidents
}) == TARGET, "Duplicate incident IDs found"

temp_file = DATA_FILE.with_suffix(".tmp")

with open(temp_file, "w", encoding="utf-8") as file:
    json.dump(
        incidents,
        file,
        indent=4,
        ensure_ascii=False
    )

temp_file.replace(DATA_FILE)


# ==========================================
# DATASET SUMMARY
# ==========================================

print("\n" + "=" * 50)
print("FAILGUARD AI - DATASET GENERATION")
print("=" * 50)

print("Original incidents:", original_count)
print("New incidents:", len(incidents) - original_count)
print("Total incidents:", len(incidents))
print("Unique incident IDs:", len(existing_ids))
print("Dataset type: Synthetic")
print("Duplicate IDs: 0")

print("\nCATEGORY DISTRIBUTION\n")

category_counts = Counter(
    item["category"] for item in incidents
)

for category, count in sorted(category_counts.items()):
    print(f"{category:<20} : {count}")

print("\nDataset saved:", DATA_FILE)
print("Original backup:", BACKUP_FILE)
print("\nDATASET GENERATION COMPLETED")