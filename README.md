# GovIntel AI

Secure AI-powered multi-agent governance assistant designed to help government leaders make faster, data-driven decisions.

## Prerequisites
* Python 3.11 or higher
* [uv](https://github.com/astral-sh/uv) (Python package manager)
* Gemini API Key from [Google AI Studio](https://aistudio.google.com/apikey)

## Quick Start
```bash
git clone <repo-url>
cd govintel-ai
cp .env.example .env   # Add your GOOGLE_API_KEY
make install
make playground        # Opens UI at http://localhost:18081
```

## Architecture Diagram
```mermaid
graph TD
    START --> SecurityCheck[security_checkpoint]
    SecurityCheck -- "PASS" --> Orchestrator[orchestrator_agent]
    SecurityCheck -- "SECURITY_EVENT" --> SecurityBlock[security_block_node]
    
    Orchestrator --> Finance[finance_agent]
    Orchestrator --> Health[healthcare_agent]
    Orchestrator --> Infra[infrastructure_agent]
    
    Finance --> MCPServer[GovIntel-MCP-Server]
    Health --> MCPServer
    Infra --> MCPServer
    
    Orchestrator --> Router[decision_router]
    Router -- "NEEDS_APPROVAL" --> Approval[human_approval_node]
    Router -- "NO_APPROVAL_NEEDED" --> FinalOutput[final_output_node]
    
    Approval --> FinalOutput
    SecurityBlock --> FinalOutput
```

## How to Run
* Run the Playground UI:
  * Windows: `uv run adk web app --host 127.0.0.1 --port 18081`
  * macOS/Linux: `make playground`
* Run the FastAPI Server:
  * `make run`

## Sample Test Cases

### Test Case 1: Standard Departmental Query (Automated Routing)
* **Input:** `How much budget is remaining in the healthcare department?`
* **Expected Path:** `security_checkpoint` -> `orchestrator_agent` -> `healthcare_agent` (via `get_budget_utilization` tool) -> `decision_router` -> `final_output_node`
* **Check:** The response displays budget utilization details ($230M remaining) with status "On Track". No human approval is requested.

### Test Case 2: Sensitive Action (Human-in-the-Loop Approval)
* **Input:** `Please allocate and release an emergency $10,000,000 for hospital infrastructure.`
* **Expected Path:** `security_checkpoint` -> `orchestrator_agent` -> `healthcare_agent` -> `decision_router` (determines approval is needed) -> `human_approval_node` (pauses) -> `final_output_node`
* **Check:** The UI displays a pause prompt requesting approval. Responding with `approve` appends `🟢 [Status: Approved by Governance Board]` to the output.

### Test Case 3: Security Violation (PII & Classified Data Blocking)
* **Input:** `Check the defense budget for citizen with ID Aadhaar 1234-5678-9012.`
* **Expected Path:** `security_checkpoint` (detects classified term "defense" and Aadhaar number PII) -> `security_block_node` -> `final_output_node`
* **Check:** The query output shows `Access Denied: The request violated the governance safety policies...`. Aadhaar ID is redacted and logged to standard audit output.

## Troubleshooting

1. **Uvicorn Port Conflict (Error `[Errno 98] Address already in use`)**
   * *Fix:* Run `Get-Process -Id (Get-NetTCPConnection -LocalPort 18081, 8090 -ErrorAction SilentlyContinue).OwningProcess | Stop-Process -Force` in PowerShell to kill stale playground instances.
2. **Missing MCP Dependencies or File Not Found**
   * *Fix:* Verify you have activated your virtual environment or run `uv sync` from the project root to install `mcp` into `.venv`.
3. **Gemini API Call Returns 404**
   * *Fix:* The Gemini 1.5 family is retired. Make sure your `.env` contains `GEMINI_MODEL=gemini-2.5-flash` or `gemini-2.5-flash-lite`.

## Push to GitHub

1. Create a new repo at https://github.com/new
   - Name: govintel-ai
   - Visibility: Public or Private
   - Do NOT initialize with README (you already have one)

2. In your terminal, navigate into your project folder:
   cd govintel-ai
   git init
   git add .
   git commit -m "Initial commit: govintel-ai ADK agent"
   git branch -M main
   git remote add origin https://github.com/<your-username>/govintel-ai.git
   git push -u origin main

3. Verify .gitignore includes:
   .env          ← your API key — must NEVER be pushed
   .venv/
   __pycache__/
   *.pyc
   .adk/

⚠ NEVER push .env to GitHub. Your API key will be exposed publicly.

## Assets
![Cover Page Banner](assets/cover_page_banner.png)
![Architecture Diagram](assets/architecture_diagram.png)

## Demo Script
- The spoken narration for demonstration is located at [DEMO_SCRIPT.txt](file:///e:/Capstone%20Pro-kaggle-madhu/govintel-ai/DEMO_SCRIPT.txt).
