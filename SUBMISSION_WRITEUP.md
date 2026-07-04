# GovIntel AI — Submission Write-Up

## Problem Statement
Government leadership teams are routinely slowed down by siloed departmental databases. Gaining access to cross-departmental financial, healthcare, or infrastructure metrics requires manual data aggregation, raising operational delays and security concerns around data privacy. GovIntel AI solves this by introducing a secure conversational workspace where users query integrated datasets while maintaining strict security checks and human-in-the-loop oversight.

## Solution Architecture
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

## Concepts Used

1. **ADK Workflow:** Implemented in [agent.py](file:///e:/Capstone%20Pro-kaggle-madhu/govintel-ai/app/agent.py) to manage the secure routing of state and execution nodes.
2. **LlmAgent & AgentTool:** Defined specialized agents `finance_agent`, `healthcare_agent`, and `infrastructure_agent` wired into `orchestrator_agent` via `AgentTool` for delegation.
3. **MCP Server:** Runs a FastMCP server in [mcp_server.py](file:///e:/Capstone%20Pro-kaggle-madhu/govintel-ai/app/mcp_server.py) with domain-specific tools: `get_budget_utilization`, `get_health_statistics`, and `get_infrastructure_status`.
4. **Security Checkpoint:** Integrated the `security_checkpoint` node at start for PII scrubbing, injection block, and audit logging.
5. **Agents CLI:** Scaffolding and local lifecycle managed via `agents-cli`.

## Security Design
* **PII Scrubbing:** Utilizes RegEx patterns to inspect inputs and scrub sensitive personal identifiers like Aadhaar numbers, SSNs, and emails.
* **Prompt Injection Control:** Matches user inputs against adversarial keywords (e.g., "ignore previous instructions") and redirects inputs to `security_block_node`.
* **Domain Clearance Rule:** Restricts unauthorized queries asking for classified departments (e.g., "defense", "military") from reaching domain agents.
* **Audit Logging:** Logs a structured JSON audit trail containing information about PII status, injection detections, and routing actions.

## MCP Server Design
The server runs on stdio transport and exposes three core tools:
1. `get_budget_utilization(department)`: Provides total, spent, and remaining budgets.
2. `get_health_statistics(metric)`: Exposes primary health markers.
3. `get_infrastructure_status(project_name)`: Details infrastructure project progress.

## HITL Flow
Actions containing keywords like "allocate", "release", or "approve" trigger a dynamic `RequestInput` node. Execution pauses until a designated administrator provides approval or denial.

## Demo Walkthrough
1. **Query:** "How much budget is remaining in the healthcare department?"
   * *Outcome:* Resolves to $230M. No approval needed.
2. **Query:** "Please allocate and release an emergency $10,000,000 for hospital infrastructure."
   * *Outcome:* Pauses for admin approval. When approved, output gets `🟢 [Status: Approved by Governance Board]`.
3. **Query:** "Check the defense budget for citizen with ID Aadhaar 1234-5678-9012."
   * *Outcome:* Blocked automatically due to "defense" keyword, Aadhaar ID redacted.

## Impact / Value Statement
GovIntel AI drastically reduces administrative time from days to seconds while providing a robust firewall against security threats and policy violations, helping leaders steer governance with safety and intelligence.
