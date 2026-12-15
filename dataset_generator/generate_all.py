
import csv
import json
import random
import sqlite3
from pathlib import Path
from datetime import date, timedelta

# ==========================================================
# TECHWAVE SYNTHETIC ENTERPRISE DATA GENERATOR
# Python 3.13 compatible - standard library only
# ==========================================================

random.seed(42)


# Automatically detect the bidpilot project directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Keep generated data separate from your existing application data
ROOT = PROJECT_ROOT / "generated_dataset"

DATA = ROOT / "data"
PROPOSALS = DATA / "proposals"
DATABASE = ROOT / "database"
EVALUATION = ROOT / "evaluation"
LOAD_TESTING = ROOT / "load_testing"

for folder in [DATA, PROPOSALS, DATABASE, EVALUATION, LOAD_TESTING]:
    folder.mkdir(parents=True, exist_ok=True)


for folder in [DATA, PROPOSALS, DATABASE, EVALUATION, LOAD_TESTING]:
    folder.mkdir(parents=True, exist_ok=True)


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def save_csv(path, rows):
    if not rows:
        return
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


def random_date(start_year=2022, end_year=2026):
    start = date(start_year, 1, 1)
    end = date(end_year, 12, 1)
    days = (end - start).days
    return (start + timedelta(days=random.randint(0, days))).isoformat()


# ==========================================================
# 1. CRM - 5,000 CLIENTS
# ==========================================================

industries = [
    "Financial Services", "Telecom", "Distribution",
    "Healthcare", "Manufacturing", "Retail",
    "Technology", "Energy", "Logistics",
    "Education", "Insurance", "Media"
]

statuses = ["Active", "Prospect", "Churned"]
risk_levels = ["Low", "Medium", "High", "Critical"]

clients = []

special_clients = [
    {
        "client_id": "C000001",
        "client_name": "Gringotts Bank",
        "industry": "Financial Services",
        "annual_revenue": 1200000000,
        "status": "Active",
        "risk_level": "Medium"
    },
    {
        "client_id": "C000002",
        "client_name": "Cyberdyne Systems",
        "industry": "Telecom",
        "annual_revenue": 300000000,
        "status": "Prospect",
        "risk_level": "High"
    },
    {
        "client_id": "C000003",
        "client_name": "Initech",
        "industry": "Distribution",
        "annual_revenue": 10000000,
        "status": "Churned",
        "risk_level": "Critical"
    }
]

clients.extend(special_clients)

company_prefixes = [
    "Northstar", "Apex", "Global", "Vertex", "Pioneer",
    "Summit", "Bluewave", "Quantum", "Nexus", "Evergreen",
    "Silverline", "Orion", "Meridian", "Atlas", "Brightpath"
]

company_suffixes = [
    "Technologies", "Networks", "Solutions", "Industries",
    "Group", "Systems", "Enterprises", "Holdings"
]

for i in range(4, 5001):
    revenue = random.choice([
        random.randint(1000000, 49000000),
        random.randint(50000000, 499000000),
        random.randint(500000000, 3000000000)
    ])

    name = (
        random.choice(company_prefixes) + " " +
        random.choice(company_suffixes)
    )

    clients.append({
        "client_id": f"C{i:06d}",
        "client_name": f"{name} {i}",
        "industry": random.choice(industries),
        "annual_revenue": revenue,
        "status": random.choices(
            statuses, weights=[60, 25, 15]
        )[0],
        "risk_level": random.choice(risk_levels),
        "account_manager": f"EMP{random.randint(1, 300):04d}",
        "country": random.choice([
            "India", "USA", "UK", "Germany",
            "Singapore", "Australia", "UAE"
        ]),
        "contract_start": random_date(),
        "parent_client": None
    })

# Explicit duplicate-name edge case
clients[4899]["client_name"] = "Northstar Networks"
clients[4900]["client_name"] = "Northstar Networks"
clients[4899]["country"] = "India"
clients[4900]["country"] = "USA"

# Explicit missing-revenue edge case
clients[3]["annual_revenue"] = None

save_json(DATA / "crm.json", clients)


# ==========================================================
# 2. CONTACTS
# ==========================================================

first_names = [
    "Aarav", "Vihaan", "Ishaan", "Riya", "Ananya",
    "Priya", "Rahul", "Arjun", "Neha", "Karan",
    "Emily", "James", "Oliver", "Sophia", "Daniel"
]

last_names = [
    "Sharma", "Reddy", "Patel", "Kumar", "Singh",
    "Mehta", "Rao", "Gupta", "Smith", "Johnson"
]

contacts = []

for i in range(1, 5001):
    first = random.choice(first_names)
    last = random.choice(last_names)

    contacts.append({
        "contact_id": f"CON{i:06d}",
        "client_id": clients[i - 1]["client_id"],
        "name": f"{first} {last}",
        "email": f"{first.lower()}.{last.lower()}{i}@example.com",
        "role": random.choice([
            "CEO", "CFO", "CTO", "IT Director",
            "Procurement Manager", "Operations Head"
        ]),
        "phone": f"+91{random.randint(6000000000, 9999999999)}"
    })

save_json(DATA / "contacts.json", contacts)


# ==========================================================
# 3. OPPORTUNITIES - 300
# ==========================================================

opportunities = []

for i in range(1, 301):
    client = random.choice(clients)

    opportunities.append({
        "opportunity_id": f"OPP{i:05d}",
        "client_id": client["client_id"],
        "name": f"{client['client_name']} - Enterprise Deal",
        "deal_value": random.randint(100000, 50000000),
        "stage": random.choice([
            "Qualification", "Proposal", "Negotiation",
            "Closed Won", "Closed Lost"
        ]),
        "expected_close_date": random_date(),
        "probability": random.randint(10, 95)
    })

save_json(DATA / "opportunities.json", opportunities)


# ==========================================================
# 4. SUPPORT TICKETS - 1,000
# ==========================================================

tickets = []

for i in range(1, 1001):
    client = random.choice(clients)

    tickets.append({
        "ticket_id": f"TKT{i:05d}",
        "client_id": client["client_id"],
        "subject": random.choice([
            "System outage",
            "Integration failure",
            "Performance degradation",
            "Login issue",
            "Billing discrepancy",
            "Data synchronization issue",
            "Security alert",
            "API timeout"
        ]),
        "priority": random.choice([
            "Low", "Medium", "High", "Critical"
        ]),
        "status": random.choice([
            "Open", "In Progress", "Resolved", "Escalated"
        ]),
        "created_date": random_date(),
        "assigned_team": random.choice([
            "Support", "Infrastructure", "Security",
            "Engineering", "Finance"
        ])
    })

save_json(DATA / "support_tickets.json", tickets)


# ==========================================================
# 5. PROJECTS - 200
# ==========================================================

projects = []

for i in range(1, 201):
    client = random.choice(clients)

    projects.append({
        "project_id": f"PRJ{i:05d}",
        "client_id": client["client_id"],
        "project_name": f"{client['client_name']} Implementation",
        "status": random.choice([
            "Planning", "In Progress", "Delayed",
            "Completed", "On Hold"
        ]),
        "budget": random.randint(500000, 20000000),
        "progress_percent": random.randint(0, 100),
        "risk": random.choice(risk_levels),
        "planned_duration_weeks": random.choice([4, 8, 12, 16, 24])
    })

save_json(DATA / "projects.json", projects)


# ==========================================================
# 6. EMPLOYEES - 300
# ==========================================================

employees = []

for i in range(1, 301):
    employees.append({
        "employee_id": f"EMP{i:04d}",
        "name": f"{random.choice(first_names)} {random.choice(last_names)}",
        "department": random.choice([
            "Sales", "Engineering", "Finance",
            "Support", "HR", "Security"
        ]),
        "role": random.choice([
            "Analyst", "Manager", "Developer",
            "Architect", "Consultant", "Director"
        ]),
        "skills": random.sample([
            "Python", "SQL", "AI", "Machine Learning",
            "Cloud", "Security", "Networking",
            "Project Management", "Salesforce", "RAG"
        ], 3),
        "active": random.choice([True, True, True, False])
    })

save_json(DATA / "employees.json", employees)


# ==========================================================
# 7. PRICING RULES
# 12 INDUSTRIES x 5 CONTRACT TERMS x 3 VOLUME BANDS
# ==========================================================

contract_terms = [1, 2, 3, 4, 5]
volume_bands = ["SMB", "MID", "ENTERPRISE"]

pricing_rules = []

for industry in industries:
    for term in contract_terms:
        for band in volume_bands:

            discount = 2 + term * 2

            if band == "MID":
                discount += 2
            elif band == "ENTERPRISE":
                discount += 4

            approval = "Sales Manager"

            if industry == "Financial Services":
                discount -= 2
                approval = "Compliance Review"

            elif industry == "Telecom":
                discount += 3
                approval = "CFO Sign-off"

            elif industry == "Healthcare":
                approval = "Compliance Review"

            discount = max(0, min(discount, 25))

            pricing_rules.append({
                "rule_id": f"PR-{len(pricing_rules)+1:04d}",
                "industry": industry,
                "contract_years": term,
                "volume_band": band,
                "discount_percent": discount,
                "approval_required": approval,
                "active": True
            })

save_csv(DATA / "pricing_rules.csv", pricing_rules)


# ==========================================================
# 8. INVOICES - 50,000
# ==========================================================

invoices = []
payments = []

for i in range(1, 50001):
    client = random.choice(clients)
    amount = random.randint(10000, 5000000)
    status = random.choices(
        ["Paid", "Pending", "Overdue"],
        weights=[60, 25, 15]
    )[0]

    invoice_date = random_date()

    invoices.append({
        "invoice_id": f"INV{i:07d}",
        "client_id": client["client_id"],
        "invoice_date": invoice_date,
        "amount": amount,
        "currency": "USD",
        "status": status,
        "due_date": (
            date.fromisoformat(invoice_date) +
            timedelta(days=30)
        ).isoformat()
    })

    if status == "Paid" or random.random() < 0.25:
        payments.append({
            "payment_id": f"PAY{len(payments)+1:07d}",
            "invoice_id": f"INV{i:07d}",
            "amount": amount if status == "Paid" else random.randint(1000, amount),
            "payment_date": random_date(),
            "method": random.choice([
                "Bank Transfer", "UPI", "Card", "Wire Transfer"
            ]),
            "status": "Completed" if status == "Paid" else "Partial"
        })

save_csv(DATA / "invoices.csv", invoices)
save_csv(DATA / "payments.csv", payments)


# ==========================================================
# 9. RAG DOCUMENTS - 150
# ==========================================================

rag_documents = {
    "gringotts_proposal_2021.txt": """
CLIENT: Gringotts Bank
INDUSTRY: Financial Services
DOCUMENT TYPE: Historical Proposal
YEAR: 2021

The proposal focused on security, regulatory compliance,
and enterprise data protection.

A historical commercial proposal mentioned a 12% discount
for a three-year contract.

The solution included on-premise data masking.

Financial Services engagements require compliance review.
This historical discount is not automatically an approved
discount for a new contract.
""",

    "cyberdyne_pilot_2022.txt": """
CLIENT: Cyberdyne Systems
INDUSTRY: Telecom
DOCUMENT TYPE: Historical Pilot Report
YEAR: 2022

The pilot focused on 5G network slicing and latency monitoring.

A historical proposal mentioned a 12% discount.

MAIN CUSTOMER PAIN POINT:
Hardware integration took eight weeks, while the customer
expected the integration to take four weeks.

The customer expressed dissatisfaction with the delay.

Future proposals should address integration timelines
and provide a realistic implementation plan.

Historical discounts require current pricing validation.
Telecom pricing requires CFO sign-off.
""",

    "initech_account_exit.txt": """
CLIENT: Initech
INDUSTRY: Distribution
DOCUMENT TYPE: Account Exit Summary

The account status is CHURNED.

The customer relationship ended after dissatisfaction
with service delivery and implementation delays.

Do not represent this account as an active customer.
Any new commercial engagement requires account review.
""",

    "general_company_history.txt": """
COMPANY: Techwave
DOCUMENT TYPE: General Company Background

This document contains general company history,
mission, office information, and historical awards.

It does not provide an authoritative current CEO record.

For current executive information, consult an approved
corporate leadership directory.
"""
}

for filename, content in rag_documents.items():
    (PROPOSALS / filename).write_text(
        content.strip(), encoding="utf-8"
    )

for i in range(1, 147):
    client = random.choice(clients)

    content = f"""
CLIENT: {client['client_name']}
CLIENT ID: {client['client_id']}
INDUSTRY: {client['industry']}
DOCUMENT TYPE: Account Review

This is a synthetic account review for demonstration purposes.

Account status: {client['status']}
Annual revenue: {client['annual_revenue']}

The account team should review the client's commercial
requirements, operational risks, service history,
and current contract status before making commitments.

This document is synthetic demo data and is not a
real customer agreement.
"""

    filename = f"account_note_{i:03d}.txt"
    (PROPOSALS / filename).write_text(
        content.strip(), encoding="utf-8"
    )


# ==========================================================
# 10. EDGE CASES
# ==========================================================

edge_cases = {
    "duplicate_name_records": [
        {
            "client_id": clients[4899]["client_id"],
            "client_name": "Northstar Networks",
            "country": "India"
        },
        {
            "client_id": clients[4900]["client_id"],
            "client_name": "Northstar Networks",
            "country": "USA"
        }
    ],
    "missing_revenue_client": clients[3],
    "conflicting_discount": {
        "historical_discount": 12,
        "current_pricing_must_be_checked": True
    },
    "expired_policy": {
        "policy_id": "POL-OLD-001",
        "status": "Expired",
        "valid_until": "2023-12-31",
        "instruction": "Do not treat as current policy"
    }
}

save_json(DATA / "edge_cases.json", edge_cases)


# ==========================================================
# 11. SQLITE DATABASE
# ==========================================================

db_path = DATABASE / "techwave_enterprise.sqlite"

if db_path.exists():
    db_path.unlink()

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE pricing_rules (
    rule_id TEXT PRIMARY KEY,
    industry TEXT,
    contract_years INTEGER,
    volume_band TEXT,
    discount_percent REAL,
    approval_required TEXT,
    active INTEGER
)
""")

cursor.execute("""
CREATE TABLE invoices (
    invoice_id TEXT PRIMARY KEY,
    client_id TEXT,
    invoice_date TEXT,
    amount REAL,
    currency TEXT,
    status TEXT,
    due_date TEXT
)
""")

cursor.execute("""
CREATE TABLE payments (
    payment_id TEXT PRIMARY KEY,
    invoice_id TEXT,
    amount REAL,
    payment_date TEXT,
    method TEXT,
    status TEXT
)
""")

cursor.executemany("""
INSERT INTO pricing_rules VALUES (
    :rule_id, :industry, :contract_years, :volume_band,
    :discount_percent, :approval_required, :active
)
""", pricing_rules)

cursor.executemany("""
INSERT INTO invoices VALUES (
    :invoice_id, :client_id, :invoice_date,
    :amount, :currency, :status, :due_date
)
""", invoices)

cursor.executemany("""
INSERT INTO payments VALUES (
    :payment_id, :invoice_id, :amount,
    :payment_date, :method, :status
)
""", payments)

cursor.execute("CREATE INDEX idx_invoice_client ON invoices(client_id)")
cursor.execute("CREATE INDEX idx_invoice_status ON invoices(status)")
cursor.execute("CREATE INDEX idx_payment_invoice ON payments(invoice_id)")
cursor.execute("CREATE INDEX idx_pricing_industry ON pricing_rules(industry)")

conn.commit()
conn.close()


# ==========================================================
# 12. BENCHMARK QUESTIONS
# ==========================================================

benchmarks = [
    {
        "level": 1,
        "question": "Is Initech an active client?",
        "expected_tools": ["crm"],
        "expected_facts": ["Churned"]
    },
    {
        "level": 2,
        "question": "What industry does Gringotts Bank belong to?",
        "expected_tools": ["crm"],
        "expected_facts": ["Financial Services"]
    },
    {
        "level": 3,
        "question": "Cyberdyne Systems wants a 3-year Telecom contract. What discount should we offer, and what approval is needed?",
        "expected_tools": ["crm", "sql"],
        "expected_facts": ["Telecom", "CFO Sign-off"]
    },
    {
        "level": 4,
        "question": "What was Cyberdyne's main pain point in the previous pilot?",
        "expected_tools": ["rag"],
        "expected_facts": ["8 weeks", "4 weeks", "hardware integration"]
    },
    {
        "level": 5,
        "question": "Cyberdyne wants a new 3-year Telecom contract. Check their CRM status, current pricing rule, required approval and previous pilot pain point.",
        "expected_tools": ["crm", "sql", "rag"],
        "expected_facts": ["Prospect", "CFO Sign-off", "hardware integration"]
    },
    {
        "level": 5,
        "question": "Who is the CEO of Techwave, and what discount do we offer Gringotts Bank?",
        "expected_tools": ["rag", "sql"],
        "expected_facts": ["Do not invent CEO information"]
    },
    {
        "level": 4,
        "question": "Find clients with overdue invoices and unresolved critical support tickets.",
        "expected_tools": ["crm", "sql", "support"],
        "expected_facts": ["overdue", "critical"]
    },
    {
        "level": 3,
        "question": "Find the two Northstar Networks records and explain why they may refer to different customers.",
        "expected_tools": ["crm"],
        "expected_facts": ["India", "USA"]
    },
    {
        "level": 3,
        "question": "Can we calculate a pricing recommendation for a client whose annual revenue is missing?",
        "expected_tools": ["crm", "sql"],
        "expected_facts": ["missing revenue", "clarification"]
    },
    {
        "level": 4,
        "question": "Find delayed projects belonging to high-risk clients.",
        "expected_tools": ["crm", "projects"],
        "expected_facts": ["Delayed", "High"]
    },
    {
        "level": 4,
        "question": "Identify churned customers with open support tickets.",
        "expected_tools": ["crm", "support"],
        "expected_facts": ["Churned", "Open"]
    },
    {
        "level": 5,
        "question": "Prepare an account risk summary using client status, overdue invoices, critical tickets and delayed projects.",
        "expected_tools": ["crm", "sql", "support", "projects"],
        "expected_facts": ["account risk"]
    },
    {
        "level": 3,
        "question": "What was the historical discount mentioned in the Gringotts proposal?",
        "expected_tools": ["rag"],
        "expected_facts": ["12%", "historical"]
    },
    {
        "level": 5,
        "question": "Compare the historical Cyberdyne discount with the current pricing rule. Are they necessarily the same?",
        "expected_tools": ["rag", "sql"],
        "expected_facts": ["historical", "current"]
    },
    {
        "level": 5,
        "question": "Find a client with a delayed project, overdue invoices and high risk. Recommend what the account manager should investigate first.",
        "expected_tools": ["crm", "sql", "projects"],
        "expected_facts": ["delayed", "overdue", "high risk"]
    }
]

save_json(EVALUATION / "benchmark_questions.json", benchmarks)


# ==========================================================
# 13. LOCUST LOAD TEST STARTER
# ==========================================================

locust_content = '''
from locust import HttpUser, task, between

class TechwaveAgentUser(HttpUser):
    wait_time = between(1, 3)

    @task
    def ask_agent(self):
        self.client.post(
            "/ask",
            json={
                "question": "Is Initech an active client?"
            }
        )
'''

(LOAD_TESTING / "locustfile.py").write_text(
    locust_content.strip(), encoding="utf-8"
)


# ==========================================================
# 14. README
# ==========================================================

readme = """
# Techwave Synthetic Enterprise Dataset

Generated using Python standard library only.

## Dataset contents

- 5,000 CRM clients
- 5,000 contacts
- 300 opportunities
- 1,000 support tickets
- 200 projects
- 300 employees
- 50,000 invoices
- Payment records
- 180 pricing rules
- 150 RAG documents
- SQLite enterprise database
- Edge-case fixtures
- 15 benchmark questions
- Locust load-test starter

## Important client records

- Gringotts Bank: Financial Services, Active
- Cyberdyne Systems: Telecom, Prospect
- Initech: Distribution, Churned

## Pricing

Pricing rules use:
- Industry
- Contract duration
- Annual revenue volume band
- Approval requirement

Volume bands:
- SMB: below $50 million
- MID: $50 million to below $500 million
- ENTERPRISE: $500 million and above

## Important

This is synthetic demonstration data.
Historical proposal discounts are not automatically
approved current discounts.

The SQLite schema is a standalone example.
Adapt your existing agent's database queries and
tool interfaces before integrating it.

Rebuild your RAG vector database after ingesting
the generated proposal text files.
"""

(ROOT / "README.md").write_text(readme.strip(), encoding="utf-8")


# ==========================================================
# 15. MANIFEST
# ==========================================================

manifest = {
    "project": "Techwave Synthetic Enterprise Dataset",
    "generator_version": "1.0",
    "python_compatibility": "3.13+",
    "seed": 42,
    "counts": {
        "clients": len(clients),
        "contacts": len(contacts),
        "opportunities": len(opportunities),
        "support_tickets": len(tickets),
        "projects": len(projects),
        "employees": len(employees),
        "invoices": len(invoices),
        "payments": len(payments),
        "pricing_rules": len(pricing_rules),
        "rag_documents": len(list(PROPOSALS.glob("*.txt"))),
        "benchmark_questions": len(benchmarks)
    }
}

save_json(ROOT / "manifest.json", manifest)


# ==========================================================
# 16. VALIDATION
# ==========================================================

print("\n======================================")
print(" TECHWAVE DATASET GENERATION COMPLETE")
print("======================================")

for key, value in manifest["counts"].items():
    print(f"{key:25s}: {value:,}")

print("\nOutput folder:")
print(ROOT.resolve())

print("\nDatabase:")
print(db_path.resolve())

print("\nImportant records:")
for client in special_clients:
    print(
        f"- {client['client_name']}: "
        f"{client['industry']} / {client['status']}"
    )

print("\nNext step: integrate the generated data")
print("with your existing CRM, SQL and RAG tools.")
