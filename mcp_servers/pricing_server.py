from mcp.server import MCPServer
import sqlite3
import os
import json

mcp = MCPServer("PricingServer")

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, 'generated_dataset', 'database', 'techwave_enterprise.sqlite')

@mcp.tool()
def get_pricing_rule(industry: str, contract_years: int, volume_band: str) -> str:
    """
    Get the current pricing rule based on industry, contract years, and volume band.
    volume_band must be SMB, MID, or ENTERPRISE.
    """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        query = """
            SELECT discount_percent, approval_required 
            FROM pricing_rules 
            WHERE LOWER(industry) = LOWER(?) AND contract_years = ? AND UPPER(volume_band) = UPPER(?) AND active = 1
        """
        cursor.execute(query, (industry, contract_years, volume_band))
        result = cursor.fetchone()
        
        if result:
            return f"Discount: {result[0]}%. Approval Required: {result[1]}."
        else:
            return f"No active pricing rule found for {industry}, {contract_years} years, {volume_band} band."
    except sqlite3.OperationalError as e:
        return f"Database error: {e}"
    finally:
        conn.close()

@mcp.tool()
def get_overdue_invoices(client_id: str) -> str:
    """
    Get any overdue invoices for a specific client using their client_id (e.g., C000001).
    """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        query = """
            SELECT invoice_id, amount, due_date 
            FROM invoices 
            WHERE client_id = ? AND LOWER(status) = 'overdue'
        """
        cursor.execute(query, (client_id,))
        results = cursor.fetchall()
        
        if results:
            invoices = [{"invoice_id": r[0], "amount": r[1], "due_date": r[2]} for r in results]
            return json.dumps(invoices, indent=2)
        else:
            return f"No overdue invoices found for client ID {client_id}."
    except sqlite3.OperationalError as e:
        return f"Database error: {e}"
    finally:
        conn.close()

if __name__ == "__main__":
    mcp.run()