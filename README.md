# 🛡️ FailGuard AI

### Remember. Learn. Prevent.

**Memory-Powered IT Incident Response and Deployment Risk Intelligence**

Built for HackWithHyderabad 4.0  
Domain: Engineering & DevOps  
Theme: AI Agents That Learn Using Hindsight

---

## Overview

FailGuard AI is an intelligent incident response assistant that learns from historical software failures, successful resolutions, unsuccessful troubleshooting attempts, and engineer feedback.

Unlike conventional AI assistants that analyze every incident independently, FailGuard AI uses persistent memory to retrieve relevant past experiences and support evidence-based engineering decisions.

## Problem Statement

IT teams frequently encounter recurring software failures. Valuable troubleshooting knowledge is often scattered across incident reports, logs, and individual engineers.

This leads to:

- Repeated unsuccessful troubleshooting attempts.
- Delayed incident resolution.
- Loss of operational knowledge.
- Risky production deployments.
- Increased dependency on experienced engineers.

## Our Solution

FailGuard AI combines large language models, persistent memory, historical incident records, and engineer feedback to assist IT teams in investigating incidents and preventing recurring failures.

The system supports both reactive incident response and proactive deployment risk assessment.

## Key Features

| Feature | Description |
|---|---|
| Intelligent Dashboard | Visualizes incident statistics and operational trends. |
| Incident Analyzer | Generates memory-assisted incident analysis and recommendations. |
| Incident Management | Registers, investigates, and resolves incidents. |
| Deployment Risk Assessment | Evaluates planned releases and identifies potential risks. |
| Memory Comparison | Compares AI responses with and without historical memory. |
| Engineer Feedback | Captures successful and unsuccessful troubleshooting experiences. |
| Incident History | Provides searchable historical incident records. |
| Band AI Integration | Enables live incident analysis through Band Desktop rooms. |
| Evidence Verification | Matches retrieved historical incident references against SQLite records. |

## System Architecture

```text
        Engineer / IT Operations Team
                     |
         +-----------+-----------+
         |                       |
   Streamlit UI            Band AI Desktop
         |                       |
         |               REST + WebSocket
         |                       |
         +-----------+-----------+
                     |
              FailGuard AI Agent
                     |
       +-------------+-------------+
       |             |             |
   Hindsight       Groq          SQLite
    Memory          LLM         Database
       |             |             |
       +-------------+-------------+
                     |
       Evidence-Assisted Recommendations
                     |
           Engineer Feedback
                     |
              Continuous Learning
```

## How Hindsight Powers FailGuard AI

Hindsight is the core persistent memory layer of the application.

1. **Retain:** Store historical incidents, failed solutions, successful resolutions, and engineer feedback.
2. **Recall:** Retrieve potentially relevant memories when a new incident is reported.
3. **Filter:** Select relevant memory fragments using technical-category and keyword matching.
4. **Verify:** Match historical incident references against local database records.
5. **Reason:** Generate recommendations using current incident details and retrieved evidence.
6. **Learn:** Retain newly reported resolutions and feedback for future investigations.

This creates a continuous learning cycle without requiring model retraining.

## Band AI Desktop Integration

FailGuard AI is registered as an external Band agent and communicates through REST APIs and WebSocket subscriptions.

Engineers can submit incident descriptions directly through Band rooms and receive memory-assisted AI responses.

The integration uses the existing FailGuard AI backend, allowing the same intelligence to be accessed through both Streamlit and Band Desktop.

Live incident messaging has been successfully demonstrated.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application development |
| Streamlit | Interactive web interface |
| Hindsight | Persistent agent memory |
| Groq | Large language model inference |
| Band AI Desktop | Agent communication |
| SQLite | Structured incident storage |
| Pandas | Data processing |
| Plotly | Interactive visualizations |
| HTTPX and WebSockets | Band communication |

## Dataset

The project includes 200 synthetic historical IT incident records covering 12 technical categories.

- Network
- Database
- Authentication
- Security
- Performance
- Deployment
- Infrastructure
- Storage
- Application
- Memory
- Configuration
- Hardware

Each historical incident contains a problem description, severity, root cause, failed solution, successful solution, resolution time, and status.

The dataset is designed for demonstration and testing. It does not represent verified real-world enterprise incidents.

## Project Structure

```text
FailGuardAI/
├── agents/
│   ├── incident_agent.py
│   ├── deployment_agent.py
│   └── comparison_agent.py
├── services/
│   ├── memory_service.py
│   ├── llm_service.py
│   ├── seed_memory.py
│   ├── feedback_service.py
│   └── incident_service.py
├── database/
│   └── db.py
├── data/
│   ├── incidents.json
│   └── generate_incidents.py
├── utils/
│   └── memory_filter.py
├── .streamlit/
│   └── config.toml
├── app.py
├── band_agent.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the repository

Clone this repository using GitHub and open the project directory.

### 2. Create a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file using `.env.example` as a reference.

Configure your own Groq API key, Hindsight API key, Hindsight memory bank, and Band agent credentials.

Never commit actual API credentials to GitHub.

### 5. Initialize the database

```powershell
python -m database.db
```

### 6. Initialize historical memory

Create or configure your own Hindsight memory bank before running:

```powershell
python -m services.seed_memory
```

Run the initial memory synchronization for a fresh installation before registering new incidents.

### 7. Launch the application

```powershell
python -m streamlit run app.py
```

### 8. Start the Band agent

Register an external agent in Band, configure its credentials, and add it to a Band room.

Open another terminal with the virtual environment activated and run:

```powershell
python band_agent.py
```

Keep the terminal running while communicating with the agent through Band Desktop.

## Demonstration Scenario

### Payment API Connection Timeout

An engineer reports frequent database connection timeouts during peak traffic. Restarting the application has already failed.

**Without memory:**

The AI generates general troubleshooting recommendations based on the supplied incident description.

**With Hindsight memory:**

The agent retrieves historical evidence, identifies previously unsuccessful approaches, and provides context-aware troubleshooting recommendations.

After the engineer resolves the incident, the reported solution can be retained for future investigations.

## Innovation

- Persistent operational memory instead of isolated AI conversations.
- Learning from both successful and unsuccessful troubleshooting attempts.
- Historical evidence verification against structured incident records.
- Proactive deployment risk assessment.
- Multiple interfaces for accessing the same AI intelligence.
- Human-in-the-loop engineering decisions.

## Current Validation

- Historical incident dataset imported into SQLite.
- Hindsight memory retention and retrieval demonstrated.
- Incident registration and resolution workflow demonstrated.
- Engineer feedback synchronization demonstrated.
- Memory-enabled and memory-disabled responses compared.
- Deployment risk assessment tested through Streamlit.
- Live Band Desktop incident communication demonstrated.

## Limitations

- Historical records are primarily synthetic demonstration data.
- Memory relevance filtering is heuristic and may miss relevant incidents.
- Historical record verification does not establish the correctness of a current diagnosis.
- Memory selection statistics do not represent AI accuracy.
- Band deployment command routing requires further validation.
- Automatic WebSocket reconnection and production-grade reliability require further development.
- The system provides recommendations and does not autonomously execute production infrastructure changes.

All production decisions require qualified engineer verification and approval.

## Future Scope

- Integration with enterprise monitoring and ticketing platforms.
- Improved semantic memory ranking.
- Automated log analysis