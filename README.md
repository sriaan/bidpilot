# BidPilot — Enterprise Agentic RFP Copilot

**Theme:** Accelerators for Client Use Cases  
**Focus Area:** Business Functions – Agentic AI  
**Architecture:** Model Context Protocol (MCP v2.x) + Agentic Orchestration + Hybrid RAG (SQL + Vector DB) + Public Market Data

BidPilot is an enterprise-grade AI assistant for pre-sales and account teams. It autonomously routes questions across internal CRM, pricing, invoices, operations, historical RAG documents, and real public company/country data — then synthesizes a cited, guardrailed answer.

---

## Architecture

- **Agent:** Gemini 3.5 Flash (`google-genai` SDK) with a multi-step tool-calling loop
- **Protocol:** MCP v2.x over `stdio` (`mcp.server.MCPServer` + `ClientSession`)
- **UI:** Streamlit (dark enterprise theme, right-aligned user chat, trace popover)
- **Data:**
  - 5,000 synthetic CRM clients (JSON)
  - 180 pricing rules + 50,000 invoices (SQLite)
  - 150 synthetic proposals/account notes (ChromaDB vector store)
  - 1,000 support tickets + 200 projects (JSON)
  - Live public data: SEC EDGAR (US public companies) + World Bank (macro indicators) with local cache fallback

### Connected MCP Servers (5 servers / 8 tools)

| Server | File | Tools |
|---|---|---|
| CRM | `mcp_servers/crm_server.py` | `get_client_profile` |
| Pricing & Finance | `mcp_servers/pricing_server.py` | `get_pricing_rule`, `get_overdue_invoices` |
| Knowledge (RAG) | `mcp_servers/knowledge_server.py` | `search_past_proposals` |
| Operations | `mcp_servers/operations_server.py` | `get_critical_tickets`, `get_delayed_projects` |
| Market Data | `mcp_servers/market_data_server.py` | `get_public_company_financials`, `get_country_risk_indicators` |

---

## Data Policy & Guardrails

- **Synthetic or public data only** — complies with the hackathon AI policy.
- **No mixing of universes:** synthetic CRM clients (e.g., Gringotts Bank, Cyberdyne Systems, Initech) are never merged with real SEC EDGAR company data.
- **No hallucinated facts:** missing revenue, duplicate client names, and unknown countries trigger explicit clarification or “not found” responses.
- **Historical vs. current separation:** historical proposal discounts are never presented as current approved pricing without SQL validation.
- **Offline demo safety:** SEC EDGAR and World Bank responses are cached in `generated_dataset/cache/public_data_cache.json`.

---

## Repository Structure

```text
bidpilot/
├── agent/ui_agent.py              # Agent orchestration + MCP client
├── mcp_servers/                   # 5 MCP servers (8 tools)
├── ui/app.py                      # Streamlit UI
├── dataset_generator/generate_all.py
├── generated_dataset/             # Synthetic data, SQLite DB, RAG docs, cache
├── setup_vector_db.py             # Builds ChromaDB from 150 proposal TXTs
├── test_market.py                 # MarketDataServer connectivity test
├── requirements.txt
├── .gitignore
└── README.md
```

---

## Environment Variables

Create a `.env` file in the project root (do not commit it):

```env
GEMINI_API_KEY=your_gemini_api_key_here
SEC_USER_AGENT=BidPilotHackathon/1.0 (your.team.email@example.com)
```

- `GEMINI_API_KEY` — Google AI Studio API key.
- `SEC_USER_AGENT` — descriptive User-Agent with a real contact email (required by SEC EDGAR).

---

## Setup & Run (Windows)

```cmd
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

REM Optional: rebuild vector DB if chroma_db is missing
python setup_vector_db.py

REM Optional: verify public data connectivity
python test_market.py

REM Launch the app
streamlit run ui/app.py
```

Open `http://localhost:8501`.

---

## Demo Prompts

1. **Multi-tool internal deal (CRM + SQL + Operations + RAG):**
   > *“Cyberdyne Systems wants a three-year Telecom contract. What current discount applies, what approval is required, what are their overdue invoices, and what was their previous pilot pain point?”*

2. **Real public company (SEC EDGAR):**
   > *“What was Microsoft’s annual revenue, revenue growth, and net margin last year?”*

3. **Country macro risk (World Bank):**
   > *“What are the latest GDP growth and inflation indicators for India?”*

4. **Guardrail — synthetic vs. public separation:**
   > *“Get me the SEC EDGAR financials for Gringotts Bank.”*
   *(Agent must state it is a synthetic/private CRM account, not on SEC EDGAR.)*

5. **Edge case — duplicate client names:**
   > *“Find the client Northstar Networks.”*
   *(Agent must detect two records and ask which one is intended.)*

---

## Model Agnosticism

Because all data access is standardized behind MCP servers, the reasoning LLM can be swapped from Gemini to a local Ollama SLM with no changes to the MCP servers or data layer.