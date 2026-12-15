from mcp.server import MCPServer
import json
import os

mcp = MCPServer("CRMServer")

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CRM_PATH = os.path.join(BASE_DIR, 'generated_dataset', 'data', 'crm.json')

@mcp.tool()
def get_client_profile(client_name: str) -> str:
    """
    Get the CRM profile for a specific client, including their client_id and annual revenue.
    """
    with open(CRM_PATH, 'r', encoding='utf-8') as file:
        crm_data = json.load(file)
    
    # crm_data is a list, so we iterate through it
    matches = [client for client in crm_data if client.get("client_name", "").lower() == client_name.lower()]

    if len(matches) > 1:
        return f"Found multiple matches for {client_name}:\n" + json.dumps(matches, indent=2)
    elif len(matches) == 1:
        return json.dumps(matches[0], indent=2)
    else:
        return f"No CRM record found for {client_name}."

if __name__ == "__main__":
    mcp.run()