import streamlit as st
import pandas as pd
import plotly.express as px

from database.db import (
    initialize_database,
    get_incidents,
    database_summary,
    save_analysis,
    get_incident_by_id
)

from agents.incident_agent import analyze_incident
from agents.deployment_agent import analyze_deployment
from agents.comparison_agent import compare_responses

from services.feedback_service import (
    submit_feedback,
    get_feedback
)


from services.incident_service import (
    create_incident,
    analyze_registered_incident,
    list_active_incidents,
    begin_investigation,
    resolve_and_learn
)

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="FailGuard AI",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

import os
import hmac
from dotenv import load_dotenv
from database.db import import_incidents

load_dotenv()
demo_password = os.getenv("DEMO_PASSWORD", "")

if not demo_password:
    st.error("DEMO_PASSWORD is not configured.")
    st.stop()

if not st.session_state.get("authenticated", False):
    st.title("🛡️ FailGuard AI")
    st.caption("Remember. Learn. Prevent.")
    with st.form("demo_login"):
        password = st.text_input("Enter access password", type="password")
        submitted = st.form_submit_button("Login")
    if submitted:
        if hmac.compare_digest(password.encode(), demo_password.encode()):
            st.session_state["authenticated"] = True
            st.rerun()
        else:
            st.error("Incorrect password.")
    st.stop()

initialize_database()
import_incidents()


# ==========================================
# CUSTOM STYLING
# ==========================================

st.markdown("""
<style>
:root { color-scheme: dark; }
.stApp { background: radial-gradient(ellipse at 85% 0%, #30205b 0%, transparent 40%), radial-gradient(ellipse at 0% 65%, #102e46 0%, transparent 45%), #080d1e; color: #e9edff; }
[data-testid="stHeader"] { background: #080d1ecc; }
.block-container { padding-top: 3rem; padding-bottom: 2rem; max-width: 1500px; }
[data-testid="stSidebar"] { background: linear-gradient(165deg,#17152f,#0b1326 65%); border-right: 1px solid #8274ff38; }
[data-testid="stSidebar"] [role="radiogroup"] { gap: 7px; }
[data-testid="stSidebar"] [role="radiogroup"] label { padding: 10px 12px; border-radius: 10px; border: 1px solid transparent; transition: background .2s; }
[data-testid="stSidebar"] [role="radiogroup"] label:hover { background: #8274ff22; }
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) { background: linear-gradient(90deg,#7355d94d,#2ccce315); border-color: #9c82ff66; }
[data-testid="stMetric"] { background: linear-gradient(145deg,#222343d9,#101c32d9); border: 1px solid #9580ff40; border-radius: 18px; padding: 20px; box-shadow: 0 8px 26px #00000035; min-height: 112px; }
[data-testid="stMetricValue"] { color: #c9b8ff; font-weight: 750; }
[data-testid="stMetricLabel"] { color: #b8c4e3; }
.stButton > button, .stDownloadButton > button, [data-testid="stFormSubmitButton"] button { border-radius: 10px; font-weight: 650; min-height: 44px; border: 1px solid #9380ff70; background: #202844; color: #f2efff; }
button[kind="primary"], button[data-testid="stBaseButton-primary"], button[data-testid="stBaseButton-primaryFormSubmit"] { background: linear-gradient(110deg,#6942db,#435ed1); color: white; border: 1px solid #a996ff; box-shadow: 0 4px 18px #7655ff40; }
.stButton > button:hover, .stDownloadButton > button:hover { border-color: #66e5ff; color: #fff; box-shadow: 0 0 15px #66e5ff25; }
[data-testid="stForm"] { background: #171e35b8; border: 1px solid #9580ff40; border-radius: 18px; padding: 20px; }
[data-testid="stTextArea"] textarea, [data-testid="stTextInput"] input, [data-testid="stNumberInput"] input { background: #10192d; color: #eef1ff; }
[data-testid="stPlotlyChart"], [data-testid="stDataFrame"] { border: 1px solid #9580ff30; border-radius: 14px; overflow: hidden; }
[data-testid="stAlert"] { border-radius: 12px; }
h1,h2,h3 { letter-spacing: -.025em; }
hr { border-color: #9380ff30 !important; }
.fg-hero { background: linear-gradient(110deg,#29234fdd,#142c46cc); border: 1px solid #9c82ff55; border-radius: 20px; padding: 24px 28px; margin-bottom: 22px; box-shadow: 0 12px 32px #00000025; }
.fg-kicker { color: #79e6f4; font-size: .72rem; font-weight: 750; letter-spacing: .16em; text-transform: uppercase; }
.fg-hero h1 { color: #f1edff; font-size: clamp(1.65rem,3vw,2.5rem); margin: 8px 0; padding: 0; }
.fg-hero p { color: #bdc9e5; margin: 0; }
.fg-brand { padding: 14px 4px 8px; }
.fg-brand strong { font-size: 1.55rem; color: #e4d8ff; }
.fg-brand small { color: #79e6f4; letter-spacing: .08em; }
</style>
""", unsafe_allow_html=True)


def hero(title, subtitle):
    # All hero strings are static application labels.
    st.markdown(f'<div class="fg-hero"><div class="fg-kicker">FAILGUARD / AI INTELLIGENCE</div><h1>{title}</h1><p>{subtitle}</p></div>', unsafe_allow_html=True)


def style_chart(fig):
    fig.update_layout(template="plotly_dark", paper_bgcolor="#151c32", plot_bgcolor="#151c32", font=dict(color="#dce4fa"), margin=dict(l=24,r=24,t=24,b=24), legend=dict(bgcolor="rgba(0,0,0,0)"))
    fig.update_xaxes(gridcolor="#38415d")
    fig.update_yaxes(gridcolor="#38415d")
    return fig



# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.markdown(' <div class="fg-brand"><div class="fg-kicker">MEMORY-POWERED SYSTEM</div><strong>🛡️ FailGuard AI</strong><br><small>INTELLIGENCE CONSOLE</small></div>', unsafe_allow_html=True)

    st.caption("Remember. Learn. Prevent.")

    st.divider()

    page = st.radio(
        "Navigation",
        [
            "Dashboard",
            "Incident Analyzer",
            "Incident Management",
            "Deployment Risk",
            "Memory Comparison",
            "Engineer Feedback",
            "Incident History"
        ],
        format_func=lambda name: {"Dashboard":"◈", "Incident Analyzer":"⌕", "Incident Management":"▣", "Deployment Risk":"△", "Memory Comparison":"⇄", "Engineer Feedback":"✦", "Incident History":"▤"}[name] + "  " + name
    )

    st.divider()

    st.subheader("Technology Stack")

    st.caption("Groq AI")
    st.caption("Hindsight Memory")
    st.caption("SQLite Database")
    st.caption("Streamlit")

    st.divider()

    st.caption("HackWithHyderabad 4.0")


# ==========================================
# DASHBOARD
# ==========================================

if page == "Dashboard":

    hero("🛡️ FailGuard AI Dashboard", "Operational intelligence and incident overview")

    st.write(
        "Memory-powered incident response "
        "and deployment risk assessment."
    )

    st.caption(
        "Includes synthetic historical data and newly registered incidents. Metrics are not verified company performance."
    )

    summary = database_summary()

    incidents = pd.DataFrame(get_incidents())

    feedback = get_feedback()

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Total Incidents",
        summary["total_incidents"]
    )

    c2.metric(
        "Resolved Incidents",
        summary["resolved_incidents"] or 0
    )

    c3.metric(
        "Avg. Resolution",
        f"{summary['avg_resolution_time'] or 0} min"
    )

    c4.metric(
        "Feedback Synced",
        sum(
            item["memory_synced"]
            for item in feedback
        )
    )

    c5, c6 = st.columns(2)
    c5.metric("Open Incidents", summary["open_incidents"])
    c6.metric("In Progress", summary["in_progress_incidents"])

    st.divider()

    severity_colors = {
        "Critical": "#ff6484",
        "High": "#ff9f66",
        "Medium": "#f5d36b",
        "Low": "#50d9b2"
    }

    if not incidents.empty:

        left, right = st.columns(2)

        with left:

            st.subheader("Incident Severity")

            severity = (
                incidents["severity"]
                .value_counts()
                .reset_index()
            )

            severity.columns = [
                "Severity", "Count"
            ]

            fig = px.pie(
                severity,
                names="Severity",
                values="Count",
                hole=0.5,
                color="Severity",
                color_discrete_map=severity_colors
            )

            st.plotly_chart(
                style_chart(fig),
                use_container_width=True
            )

        with right:

            st.subheader("Resolution Time by Service")

            fig = px.bar(
                incidents[incidents["status"] == "Resolved"],
                x="service",
                y="resolution_time_minutes",
                color="severity",
                color_discrete_map=severity_colors,
                labels={
                    "service": "Service",
                    "resolution_time_minutes": "Minutes"
                }
            )

            st.plotly_chart(
                style_chart(fig),
                use_container_width=True
            )

        st.subheader("Historical Incidents")

        st.dataframe(
            incidents[[
                "incident_id",
                "service",
                "severity",
                "problem",
                "status"
            ]],
            use_container_width=True,
            hide_index=True
        )


# ==========================================
# INCIDENT ANALYZER
# ==========================================

elif page == "Incident Analyzer":

    hero("Incident Response Agent", "Investigate failures with historical context")

    st.write(
        "Analyze any IT incident using AI "
        "and relevant historical experiences."
    )

    incident = st.text_area(
        "Describe your incident",
        value="",
        placeholder=(
            "Service: Office Network\n"
            "Problem: Internet frequently disconnects\n"
            "Symptoms: High packet loss and slow speed"
        ),
        height=200,
        key="incident_input"
    )

    use_memory = st.toggle(
        "Enable Hindsight Memory",
        value=True,
        key="incident_memory"
    )

    if st.button(
        "Analyze Incident",
        type="primary"
    ):

        # Clear previous response
        st.session_state.pop(
            "incident_result", None
        )

        current_incident = incident.strip()

        if not current_incident:

            st.warning(
                "Please enter your incident details."
            )

        else:

            try:

                with st.spinner(
                    "Analyzing your current incident..."
                ):

                    response = analyze_incident(
                        current_incident,
                        use_memory=use_memory
                    )

                    save_analysis(
                        current_incident,
                        response,
                        use_memory
                    )

                    st.session_state["incident_result"] = {
                        "incident": current_incident,
                        "response": response,
                        "memory": use_memory
                    }

            except Exception as error:

                st.error(
                    f"Analysis failed: "
                    f"{type(error).__name__}"
                )

    result = st.session_state.get(
        "incident_result"
    )

    if result:

        # Display only the matching current response
        if (
            result["incident"] == incident.strip()
            and result["memory"] == use_memory
        ):

            st.divider()

            st.subheader("Incident Submitted")

            st.code(
                result["incident"],
                language=None
            )

            if result["memory"]:

                st.info("Hindsight Memory: Enabled")

            else:

                st.info("Hindsight Memory: Disabled")

            st.subheader("AI Analysis")

            st.markdown(result["response"])

            st.download_button(
                "Download Analysis",
                data=result["response"],
                file_name="incident_analysis.md",
                mime="text/markdown"
            )

        else:

            st.caption(
                "Input changed. Click Analyze Incident "
                "to generate a new response."
            )


# ==========================================
# INCIDENT MANAGEMENT
# ==========================================

elif page == "Incident Management":
    hero("Incident Management", "Register, investigate, resolve and learn")
    st.write("Register, investigate and resolve incidents. Learn from engineer-reported outcomes.")
    notice = st.session_state.pop("management_notice", None)
    if notice:
        if notice[0] == "success":
            st.success(notice[1])
        else:
            st.warning(notice[1])

    categories = ["Network", "Database", "Authentication", "Security",
                  "Performance", "Deployment", "Infrastructure", "Storage",
                  "Application", "Memory", "Configuration", "Hardware", "Other"]

    st.subheader("1. Register New Incident")
    with st.form("register_incident_form", clear_on_submit=False):
        service = st.text_input("Service Name")
        col1, col2 = st.columns(2)
        category = col1.selectbox("Category", categories)
        severity = col2.selectbox("Severity", ["Low", "Medium", "High", "Critical"], index=1)
        problem = st.text_area("Problem Description", height=140)
        registered = st.form_submit_button("Register Incident", type="primary")
    if registered:
        try:
            result = create_incident(service, category, severity, problem)
            st.session_state["management_notice"] = ("success", f"Incident {result['incident_id']} registered successfully.")
            st.rerun()
        except ValueError as error:
            st.warning(str(error))
        except Exception as error:
            st.error(f"Registration failed: {type(error).__name__}")

    st.divider()
    st.subheader("2. Manage Active Incidents")
    active = list_active_incidents()
    if not active:
        st.info("No open or in-progress incidents. Register a new incident above.")
    else:
        st.dataframe(pd.DataFrame(active)[["incident_id", "service", "category", "severity", "status"]],
                     use_container_width=True, hide_index=True)
        options = {item["incident_id"]: f"{item['incident_id']} - {item['service']}" for item in active}
        selected = st.selectbox("Select Active Incident", list(options), format_func=lambda x: options[x])
        record = get_incident_by_id(selected)
        st.write(f"Status: {record['status']} | Severity: {record['severity']}")
        st.text(record["problem"])
        if record["status"] == "Open":
            if st.button("Start Investigation", key=f"start_{selected}"):
                try:
                    result = begin_investigation(selected)
                    st.session_state["management_notice"] = ("success" if result["success"] else "warning", result["message"])
                    st.rerun()
                except Exception as error:
                    st.error(f"Investigation update failed: {type(error).__name__}")

        use_memory = st.toggle("Enable Hindsight Memory", value=True, key="management_memory")
        if st.button("Analyze Registered Incident", type="primary"):
            st.session_state.pop("management_analysis", None)
            try:
                with st.spinner("Analyzing registered incident..."):
                    st.session_state["management_analysis"] = analyze_registered_incident(selected, use_memory)
            except Exception as error:
                st.error(f"Analysis failed: {type(error).__name__}")
        analysis = st.session_state.get("management_analysis")
        if analysis and analysis["incident_id"] == selected and analysis["memory_used"] == use_memory:
            st.markdown(analysis["response"])
            st.download_button("Download Registered Incident Analysis", analysis["response"],
                               file_name=f"{selected}_analysis.md", mime="text/markdown")

        st.divider()
        st.subheader("3. Resolve and Learn")
        st.caption("Record actual observed outcomes, not untested AI suggestions. Use synthetic examples only for demonstration and label them in the description.")
        with st.form(f"resolve_{selected}"):
            root_cause = st.text_area("Confirmed Root Cause")
            failed_solution = st.text_area("Failed Solution (optional)")
            successful_solution = st.text_area("Successful Solution")
            minutes = st.number_input("Resolution Time (minutes)", min_value=1, value=30, step=1)
            confirmed = st.checkbox("I confirm the reported resolution and authorize storing this experience in Hindsight.")
            resolved = st.form_submit_button("Resolve Incident and Learn", type="primary")
        if resolved:
            if not confirmed:
                st.warning("Confirm the resolution before submitting.")
            else:
                try:
                    with st.spinner("Saving resolution and synchronizing memory..."):
                        result = resolve_and_learn(selected, root_cause, successful_solution, int(minutes), failed_solution)
                    if result["success"]:
                        st.session_state.pop("management_analysis", None)
                        message = f"{selected}: {result['message']}"
                        if not result["memory_synced"]:
                            message += " Resolution is saved locally; memory retry is not yet implemented."
                        st.session_state["management_notice"] = ("success" if result["memory_synced"] else "warning", message)
                        st.rerun()
                    else:
                        st.warning(result["message"])
                except ValueError as error:
                    st.warning(str(error))
                except Exception as error:
                    st.error(f"Resolution failed: {type(error).__name__}. Check incident history before retrying.")


# ==========================================
# DEPLOYMENT RISK
# ==========================================

elif page == "Deployment Risk":

    hero("Deployment Risk Assessment", "Identify risks before release")

    st.write(
        "Identify potential failures before deployment."
    )

    deployment = st.text_area(
        "Describe the proposed deployment",
        value="",
        placeholder=(
            "Service: Your service name\n"
            "Changes: Planned changes\n"
            "Environment: Production or Staging\n"
            "Traffic: Expected traffic\n"
            "Rollback Plan: Available or Not available\n"
            "Load Testing: Completed or Not completed"
        ),
        height=250,
        key="deployment_input"
    )

    if st.button(
        "Assess Deployment Risk",
        type="primary"
    ):

        st.session_state.pop(
            "deployment_result", None
        )

        current_deployment = deployment.strip()

        if not current_deployment:

            st.warning(
                "Please enter deployment details."
            )

        else:

            try:

                with st.spinner(
                    "Assessing deployment risks..."
                ):

                    response = analyze_deployment(
                        current_deployment,
                        use_memory=True
                    )

                    st.session_state[
                        "deployment_result"
                    ] = {
                        "deployment": current_deployment,
                        "response": response
                    }

            except Exception as error:

                st.error(
                    f"Assessment failed: "
                    f"{type(error).__name__}"
                )

    result = st.session_state.get(
        "deployment_result"
    )

    if result:

        if (
            result["deployment"]
            == deployment.strip()
        ):

            st.divider()

            st.subheader("Deployment Submitted")

            st.code(
                result["deployment"],
                language=None
            )

            st.subheader("Risk Assessment")

            st.markdown(result["response"])

            st.download_button(
                "Download Risk Assessment",
                data=result["response"],
                file_name="deployment_risk.md",
                mime="text/markdown"
            )

        else:

            st.caption(
                "Deployment details changed. "
                "Generate a new assessment."
            )


# ==========================================
# MEMORY COMPARISON
# ==========================================

elif page == "Memory Comparison":

    hero("Hindsight Memory Comparison", "Compare general reasoning with remembered experience")

    st.write(
        "Compare general AI recommendations "
        "with experience-based recommendations."
    )

    incident = st.text_area(
        "Incident details",
        value="",
        placeholder=(
            "Enter any software or IT incident "
            "to compare both AI responses."
        ),
        height=180,
        key="comparison_input"
    )

    if st.button(
        "Compare AI Responses",
        type="primary"
    ):

        st.session_state.pop(
            "comparison_result", None
        )

        current_incident = incident.strip()

        if not current_incident:

            st.warning("Enter incident details.")

        else:

            try:

                with st.spinner(
                    "Generating both AI responses..."
                ):

                    result = compare_responses(
                        current_incident
                    )

                    result["incident"] = current_incident

                    st.session_state[
                        "comparison_result"
                    ] = result

            except Exception as error:

                st.error(
                    f"Comparison failed: "
                    f"{type(error).__name__}"
                )

    result = st.session_state.get(
        "comparison_result"
    )

    if result:

        if result["incident"] == incident.strip():

            st.divider()

            st.subheader("Incident Submitted")

            st.code(
                result["incident"],
                language=None
            )

            left, right = st.columns(2)

            with left:

                st.subheader("Without Hindsight")

                st.metric(
                    "Response Time",
                    f"{result['without_memory_time']} sec"
                )

                st.markdown(
                    result["without_memory"]
                )

            with right:

                st.subheader("With Hindsight")

                st.metric(
                    "Response Time",
                    f"{result['with_memory_time']} sec"
                )

                st.markdown(
                    result["with_memory"]
                )

        else:

            st.caption(
                "Incident details changed. "
                "Generate a new comparison."
            )


# ==========================================
# ENGINEER FEEDBACK
# ==========================================

elif page == "Engineer Feedback":

    hero("Continuous Learning", "Capture engineer-reported outcomes")

    st.write(
        "Submit solution outcomes to help "
        "FailGuard AI remember new experiences."
    )

    incidents = get_incidents()

    incident_options = {
        item["incident_id"]: (
            f"{item['incident_id']} - "
            f"{item['service']}"
        )
        for item in incidents
    }

    if incident_options:

        with st.form("feedback_form"):

            incident_id = st.selectbox(
                "Select Incident",
                options=list(incident_options),
                format_func=lambda x: incident_options[x]
            )

            solution = st.text_area(
                "Attempted Solution"
            )

            outcome = st.selectbox(
                "Outcome",
                ["Success", "Failed", "Partial"]
            )

            feedback_text = st.text_area(
                "Engineer Feedback"
            )

            submitted = st.form_submit_button(
                "Submit Feedback"
            )

        if submitted:

            if (
                not solution.strip()
                or not feedback_text.strip()
            ):

                st.warning(
                    "Complete all feedback fields."
                )

            else:

                try:

                    with st.spinner(
                        "Saving new experience..."
                    ):

                        result = submit_feedback(
                            incident_id,
                            solution.strip(),
                            outcome,
                            feedback_text.strip()
                        )

                    if result["memory_synced"]:

                        st.success(
                            "Feedback saved and synced "
                            "to Hindsight successfully!"
                        )

                    else:

                        st.warning(
                            "Feedback saved locally. "
                            "Hindsight sync failed."
                        )

                except Exception as error:

                    st.error(
                        f"Feedback failed: "
                        f"{type(error).__name__}"
                    )

    else:

        st.warning(
            "No incident records available."
        )

    st.divider()

    st.subheader("Previous Feedback")

    feedback = pd.DataFrame(get_feedback())

    if not feedback.empty:

        st.dataframe(
            feedback,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info("No feedback records available.")


# ==========================================
# INCIDENT HISTORY
# ==========================================

elif page == "Incident History":

    hero("Incident Knowledge Base", "Explore the incident archive")

    incidents = pd.DataFrame(get_incidents())

    if not incidents.empty:

        search = st.text_input(
            "Search incidents"
        )

        severity = st.selectbox(
            "Filter by severity",
            [
                "All",
                "Critical",
                "High",
                "Medium",
                "Low"
            ]
        )

        filtered = incidents.copy()

        if search:

            filtered = filtered[
                filtered["service"].str.contains(
                    search,
                    case=False,
                    regex=False,
                    na=False
                )
                |
                filtered["problem"].str.contains(
                    search,
                    case=False,
                    regex=False,
                    na=False
                )
                |
                filtered["category"].str.contains(
                    search,
                    case=False,
                    regex=False,
                    na=False
                )
                |
                filtered["incident_id"].str.contains(
                    search,
                    case=False,
                    regex=False,
                    na=False
                )
            ]

        if severity != "All":

            filtered = filtered[
                filtered["severity"] == severity
            ]

        st.caption(
            f"Showing {len(filtered)} incident records"
        )

        st.dataframe(
            filtered,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "Download Incident Records",
            data=filtered.to_csv(index=False),
            file_name="failguard_incidents.csv",
            mime="text/csv"
        )

    else:

        st.info("No incidents available.")


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "FailGuard AI | "
    "Hindsight-powered DevOps Intelligence | "
    "AI recommendations require engineer verification."
)