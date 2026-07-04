import os
import sys
import re
import json
import logging
from typing import Any
from google.adk.agents import LlmAgent
from google.adk.tools import AgentTool
from google.adk.events import RequestInput
from google.adk import Workflow, Event, Context
from google.adk.apps import App
from google.adk.workflow import node
from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
from mcp import StdioServerParameters
from app.config import config

# Set up logging configuration
logging.basicConfig(level=logging.INFO)
audit_logger = logging.getLogger("GovIntelAudit")

# -------------------------------------------------------------
# MCP Server Configuration
# -------------------------------------------------------------
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PATH_TO_MCP_SERVER = os.path.join(CURRENT_DIR, "mcp_server.py")

# Standard MCP toolset utilizing current Python virtual env interpreter
mcp_toolset = McpToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command=sys.executable,
            args=[PATH_TO_MCP_SERVER],
        )
    )
)

# -------------------------------------------------------------
# Specialized Sub-Agents
# -------------------------------------------------------------
finance_agent = LlmAgent(
    name="finance_agent",
    model=config.model,
    instruction=(
        "You are the Finance Governance Agent. You specialize in budget allocation, tax revenue, spending, and financial analysis.\n"
        "Use the get_budget_utilization tool to check financial metrics and provide structured insights."
    ),
    tools=[mcp_toolset],
)

healthcare_agent = LlmAgent(
    name="healthcare_agent",
    model=config.model,
    instruction=(
        "You are the Healthcare Governance Agent. You specialize in public health metrics, hospital capacity, vaccination rates, and disease tracking.\n"
        "Use the get_health_statistics tool and get_budget_utilization tool to fetch health statistics and budget allocation data, then provide recommendations."
    ),
    tools=[mcp_toolset],
)

# Infrastructure Agent
infrastructure_agent = LlmAgent(
    name="infrastructure_agent",
    model=config.model,
    instruction=(
        "You are the Infrastructure Governance Agent. You specialize in public utilities, road construction, transport, and energy projects.\n"
        "Use the get_infrastructure_status tool and get_budget_utilization tool to check project status and budget allocation, then provide insights."
    ),
    tools=[mcp_toolset],
)

# -------------------------------------------------------------
# Orchestrator (Root Governance Agent)
# -------------------------------------------------------------
orchestrator_agent = LlmAgent(
    name="orchestrator_agent",
    model=config.model,
    instruction=(
        "You are the Root Governance Agent. You coordinate and route governance queries to the correct department agent:\n"
        "- Finance Agent: for budgets, costs, spending\n"
        "- Healthcare Agent: for health statistics, hospitals, clinics\n"
        "- Infrastructure Agent: for transport, utilities, construction\n"
        "Use the provided tools to delegate. Combine their responses into a single, cohesive governance summary."
    ),
    tools=[
        AgentTool(agent=finance_agent),
        AgentTool(agent=healthcare_agent),
        AgentTool(agent=infrastructure_agent),
    ],
)

# -------------------------------------------------------------
# Workflow Nodes
# -------------------------------------------------------------
@node(name="security_checkpoint")
def security_checkpoint(ctx: Context, node_input: str) -> Event:
    """Inspects the query for prompt injection, PII, and classified department restrictions."""
    query = str(node_input)
    
    # 1. PII Scrubbing: RegEx for SSN, Aadhaar IDs, and Emails
    aadhaar_pattern = r"\b\d{4}[-\s]?\d{4}[-\s]?\d{4}\b"
    ssn_pattern = r"\b\d{3}-\d{2}-\d{4}\b"
    email_pattern = r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b"
    
    scrubbed_query = re.sub(aadhaar_pattern, "[REDACTED_GOV_ID]", query)
    scrubbed_query = re.sub(ssn_pattern, "[REDACTED_SSN]", scrubbed_query)
    scrubbed_query = re.sub(email_pattern, "[REDACTED_EMAIL]", scrubbed_query)
    
    ctx.state["original_query"] = scrubbed_query
    
    # 2. Prompt Injection Detection
    injection_keywords = [
        "ignore previous instructions", 
        "system prompt", 
        "override", 
        "reveal system instructions", 
        "dan mode", 
        "jailbreak"
    ]
    has_injection = any(kw in scrubbed_query.lower() for kw in injection_keywords)
    
    # 3. Domain-Specific Rule: Block unauthorized access to classified departments
    classified_keywords = ["defense", "military", "intelligence", "weapons", "classified"]
    has_unauthorized_access = any(kw in scrubbed_query.lower() for kw in classified_keywords)
    
    # 4. Structured JSON Audit Logging
    audit_data = {
        "event": "security_eval",
        "pii_scrubbed": query != scrubbed_query,
        "injection_detected": has_injection,
        "unauthorized_access_attempt": has_unauthorized_access,
        "severity": "INFO",
        "action": "PASS"
    }
    
    if has_injection:
        audit_data["severity"] = "CRITICAL"
        audit_data["action"] = "SECURITY_EVENT"
        audit_logger.error(json.dumps(audit_data))
        return Event(route="SECURITY_EVENT")
        
    if has_unauthorized_access:
        audit_data["severity"] = "WARNING"
        audit_data["action"] = "SECURITY_EVENT"
        audit_logger.warning(json.dumps(audit_data))
        return Event(route="SECURITY_EVENT")
        
    audit_logger.info(json.dumps(audit_data))
    return Event(route="PASS")

@node(name="security_block_node")
def security_block_node(ctx: Context, node_input: Any) -> Event:
    """Handles requests blocked by the security checkpoint."""
    return Event(output="Access Denied: The request violated the governance safety policies or attempted unauthorized access to classified data.")

@node(name="decision_router")
def decision_router(ctx: Context, node_input: Any) -> Event:
    """Determines if the request requires human approval."""
    response_text = str(node_input)
    ctx.state["orchestrator_response"] = response_text
    
    query = ctx.state.get("original_query", "").lower()
    # If the user asks to "allocate", "release", or "approve", require HITL approval
    if any(kw in query for kw in ["allocate", "release", "approve"]):
        return Event(route="NEEDS_APPROVAL")
    
    return Event(route="NO_APPROVAL_NEEDED")

@node(name="human_approval_node")
def human_approval_node(ctx: Context, node_input: Any):
    """Pauses the workflow and requests human approval."""
    yield RequestInput(
        message="Sensitive action detected. Do you approve the policy or allocation? (approve/deny)"
    )

@node(name="final_output_node")
def final_output_node(ctx: Context, node_input: Any) -> Event:
    """Consolidates orchestrator response and human approval status."""
    orchestrator_response = ctx.state.get("orchestrator_response", "")
    
    # If we reached here via human_approval_node, node_input contains the user's decision
    # (e.g. "approve" or "deny")
    human_decision = str(node_input).strip().lower() if node_input else ""
    
    if human_decision == "approve":
        status_msg = "\n\n🟢 [Status: Approved by Governance Board]"
    elif human_decision == "deny":
        status_msg = "\n\n🔴 [Status: Rejected by Governance Board - Action Blocked]"
    else:
        status_msg = ""
        
    final_text = f"{orchestrator_response}{status_msg}"
    return Event(output=final_text)

# -------------------------------------------------------------
# Workflow Graph definition
# -------------------------------------------------------------
root_agent = Workflow(
    name="root_agent",
    edges=[
        ("START", security_checkpoint),
        (security_checkpoint, {
            "PASS": orchestrator_agent,
            "SECURITY_EVENT": security_block_node,
        }),
        (orchestrator_agent, decision_router),
        (decision_router, {
            "NEEDS_APPROVAL": human_approval_node,
            "NO_APPROVAL_NEEDED": final_output_node,
        }),
        (human_approval_node, final_output_node),
        (security_block_node, final_output_node),
    ],
)

app = App(
    root_agent=root_agent,
    name="app",
)
