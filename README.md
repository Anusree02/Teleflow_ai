# FlowPilot AI – Intelligent Telecom Request Processing

## Project Overview
FlowPilot AI is an AI-powered telecom request processing system developed as a Proof of Concept (POC). The system uses **Google Gemini 3.6 Flash** to analyze customer requests, classify request types, detect urgency, generate draft customer responses, and produce structured outputs. A Python-based Workflow Engine then automates request routing, ticket creation, notifications, follow-ups, and audit logging.

## Key Features
- **AI-Powered Intent Classification**: Automatically categorizes requests into Billing Issue, Technical Support, or Service Modification.
- **Urgency & SLA Detection**: Evaluates severity levels (Low, Medium, High, Critical) with automatic SLA assignment.
- **Confidence Scoring & HITL Guardrail**: Generates confidence scores with configurable thresholds for Human Review on low-confidence predictions.
- **AI Response Generation**: Generates automated, professional draft customer responses based on request context.
- **Shared Critical Escalation Workflow**: Standardized protocol for high-risk and regulatory issues (supervisor alert, priority ticket, 1-hour SLA).
- **Rule-Based Offline Fallback**: Built-in fallback classifier ensuring full functional demo capabilities without an active API key.
- **Ticket Generation & Routing**: Creates unique ticket IDs (`TICK-YYYYMMDD-XXXX`) and routes requests to assigned teams.
- **Audit Logging & Notifications**: Tracks end-to-end processing steps and dispatches system notifications.
- **Interactive Operations Dashboard**: Real-time analytics built with Plotly to track ticket metrics, category distributions, and SLA performance.

## Technology Stack
- **Language**: Python 3.10+
- **Frontend Framework**: Streamlit (with custom dark glassmorphic styling)
- **AI Engine**: Google Gemini API (`google-genai` SDK using Gemini 3.6 Flash)
- **Database & ORM**: SQLite & SQLAlchemy
- **Data Visualization**: Plotly
- **Configuration**: python-dotenv

## System Architecture

```text
Customer Request
       │
       ▼
  Gemini LLM
(Request Analysis & Draft Response)
       │
       ▼
Request Type + Urgency + Confidence + Department
       │
       ▼
 Workflow Engine (HITL Check & Route)
       │
       ▼
Ticket • Notifications • Follow-up • Draft Response
       │
       ▼
   SQLite Database & Audit Logs
       │
       ▼
 Operations Dashboard
```

## Supported Request Types

| Request Type | Assigned Team | Primary Functions |
|---|---|---|
| **Billing Issue** | Billing Team | Payment disputes, refunds, overcharges, invoice queries |
| **Technical Support** | Technical Support Team | Outages, network speeds, SIM activation, connectivity issues |
| **Service Modification** | Operations Team | Plan upgrades/downgrades, international roaming, plan cancellation |

## Urgency Levels & Workflow SLA
- **Low**: Standard query, routine processing SLA.
- **Medium**: Regular ticket routing with standard turnaround.
- **High**: Elevated urgency with priority team notification.
- **Critical**: Shared Escalation Workflow (Supervisor alert, 1-hour SLA tracking, mandatory human review, and full audit logging).

## Project Structure
```text
flowpilot-ai/
│
├── app.py                     # Main Streamlit application UI & entry point
├── requirements.txt           # Python dependencies
├── .env                       # Environment variables (API Key & Thresholds)
├── ai/
│   └── gemini_classifier.py   # Gemini API integration & rule-based demo fallback
├── workflow/
│   ├── workflow_engine.py     # Main workflow dispatcher & database persistence
│   ├── billing.py             # Billing request handler
│   ├── technical.py           # Technical support request handler
│   ├── service.py             # Service modification handler
│   ├── escalation.py          # Shared critical escalation handler
│   ├── constants.py           # Enums for RequestType, Urgency, Status
│   └── result.py              # Workflow result data class
├── database/
│   ├── db.py                  # Database connection & session setup
│   └── models.py              # SQLAlchemy database models (RequestRecord)
├── dashboard/
│   └── dashboard.py           # Operations analytics & Plotly metrics
├── utils/
│   ├── audit.py               # System audit logging module
│   ├── notification.py        # System notification builder
│   └── ticket_generator.py    # Unique ticket ID generator
└── assets/                    # Styling & UI assets
```

## Setup Instructions

1. **Navigate to project directory**:
   ```bash
   cd flowpilot-ai
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Create a `.env` file and add configuration**:
   ```env
   GEMINI_API_KEY=YOUR_GEMINI_API_KEY
   CONFIDENCE_THRESHOLD=75
   ```
   *(Note: If no API key is provided, the system automatically runs in Offline Demo Mode)*

4. **Run the application**:
   ```bash
   streamlit run app.py
   ```

## Key Design Considerations
- **Separation of AI & Business Logic**: Gemini LLM handles reasoning and structured output; the Python engine enforces deterministic business rules.
- **Resilience & Fallback Engine**: System falls back gracefully to a rule-based engine if the API key is missing or calls fail.
- **Shared Escalation Architecture**: Centralized critical escalation logic eliminates duplicate code across request handlers.
- **Human-in-the-Loop (HITL) Guardrail**: Automated confidence evaluation flags uncertain requests for manual review.
- **Modular Design**: Clean layer separation (AI, Workflow, Database, UI) facilitates easy scaling and maintainability.

## Future Enhancements
- PostgreSQL integration for production persistence
- Automated Email and Microsoft Teams / Slack notifications
- RAG-based telecom knowledge base for customer self-service
- Role-Based Access Control (RBAC) for agents and supervisors
