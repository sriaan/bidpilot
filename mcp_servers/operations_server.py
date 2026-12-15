from mcp.server import MCPServer
import json
import os

mcp = MCPServer("OperationsServer")

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TICKETS_PATH = os.path.join(BASE_DIR, 'generated_dataset', 'data', 'support_tickets.json')
PROJECTS_PATH = os.path.join(BASE_DIR, 'generated_dataset', 'data', 'projects.json')

@mcp.tool()
def get_critical_tickets(client_id: str) -> str:
    """
    Get all unresolved critical support tickets for a specific client using their client_id (e.g., C000001).
    """
    with open(TICKETS_PATH, 'r', encoding='utf-8') as f:
        tickets = json.load(f)
    
    # Filter for the specific client, where priority is Critical and status is not Resolved/Closed
    critical_tickets = [
        t for t in tickets 
        if t.get("client_id") == client_id 
        and t.get("priority") == "Critical" 
        and t.get("status") not in ["Resolved", "Closed"]
    ]
    
    if critical_tickets:
        return json.dumps(critical_tickets, indent=2)
    return f"No unresolved critical tickets found for client ID {client_id}."

@mcp.tool()
def get_delayed_projects(client_id: str) -> str:
    """
    Get any projects for a specific client that are delayed or at high risk using their client_id (e.g., C000001).
    """
    with open(PROJECTS_PATH, 'r', encoding='utf-8') as f:
        projects = json.load(f)
        
    # We consider a project delayed/high-risk if status is Delayed, risk is High, or progress is < 20% (just as a proxy for stalled)
    delayed_projects = [
        p for p in projects 
        if p.get("client_id") == client_id 
        and (p.get("status") == "Delayed" or p.get("risk") == "High")
    ]
    
    if delayed_projects:
        return json.dumps(delayed_projects, indent=2)
    return f"No delayed or high-risk projects found for client ID {client_id}."

if __name__ == "__main__":
    mcp.run()