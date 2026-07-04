import os
import sys
import json
from mcp.server.fastmcp import FastMCP

# Initialize FastMCP server
mcp = FastMCP("GovIntel-MCP-Server")

# Department databases
BUDGETS = {
    "finance": {"total": 500000000, "spent": 350000000, "remaining": 150000000, "status": "On Track"},
    "healthcare": {"total": 850000000, "spent": 620000000, "remaining": 230000000, "status": "On Track"},
    "infrastructure": {"total": 1200000000, "spent": 950000000, "remaining": 250000000, "status": "Requires Review"},
    "education": {"total": 450000000, "spent": 400000000, "remaining": 50000000, "status": "Near Exhaustion"}
}

HEALTH_METRICS = {
    "vaccination_rate": "89.4% overall coverage",
    "hospital_occupancy": "68.2% across state hospitals",
    "active_cases": "120 cases per 100k citizens",
    "clinic_count": "154 primary clinics active"
}

INFRASTRUCTURE_PROJECTS = {
    "metro_line_3": {"completion": 82, "cost": 450000000, "deadline": "2027-03-01", "phase": "Testing"},
    "highway_expansion": {"completion": 45, "cost": 300000000, "deadline": "2028-06-15", "phase": "Excavation"},
    "clean_water_grid": {"completion": 95, "cost": 150000000, "deadline": "2026-12-30", "phase": "Final Checks"},
    "solar_farm_east": {"completion": 10, "cost": 200000000, "deadline": "2029-01-01", "phase": "Planning"}
}

@mcp.tool()
def get_budget_utilization(department: str) -> str:
    """Retrieve budget allocation and utilization for a specific government department.
    
    Args:
        department: The name of the department (e.g. 'finance', 'healthcare', 'infrastructure', 'education').
    """
    dept = department.lower().strip()
    if dept in BUDGETS:
        return json.dumps(BUDGETS[dept], indent=2)
    return f"Error: Department '{department}' not found. Available: {', '.join(BUDGETS.keys())}"

@mcp.tool()
def get_health_statistics(metric: str) -> str:
    """Get active public health statistics.
    
    Args:
        metric: The specific healthcare metric (e.g. 'vaccination_rate', 'hospital_occupancy', 'active_cases', 'clinic_count').
    """
    key = metric.lower().strip()
    if key in HEALTH_METRICS:
        return HEALTH_METRICS[key]
    return f"Error: Metric '{metric}' not found. Available: {', '.join(HEALTH_METRICS.keys())}"

@mcp.tool()
def get_infrastructure_status(project_name: str) -> str:
    """Get development phase and cost of key infrastructure projects.
    
    Args:
        project_name: The name of the project (e.g. 'metro_line_3', 'highway_expansion', 'clean_water_grid', 'solar_farm_east').
    """
    proj = project_name.lower().strip()
    if proj in INFRASTRUCTURE_PROJECTS:
        return json.dumps(INFRASTRUCTURE_PROJECTS[proj], indent=2)
    return f"Error: Project '{project_name}' not found. Available: {', '.join(INFRASTRUCTURE_PROJECTS.keys())}"

if __name__ == "__main__":
    mcp.run()
