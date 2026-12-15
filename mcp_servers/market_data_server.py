from mcp.server import MCPServer
import json
import os
import urllib.request
from datetime import date, datetime, timezone

mcp = MCPServer("MarketDataServer")

# ==========================================================
# EDIT THIS LINE: SEC EDGAR requires a descriptive
# User-Agent with a contact email.
# ==========================================================
SEC_USER_AGENT = os.environ.get(
    "SEC_USER_AGENT",
    "BidPilotHackathon/1.0 (bidpilot.team@example.com)"
)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE_DIR = os.path.join(BASE_DIR, "generated_dataset", "cache")
CACHE_PATH = os.path.join(CACHE_DIR, "public_data_cache.json")
HTTP_TIMEOUT = 15

_tickers_memo = None


# ----------------------------------------------------------
# Cache helpers
# ----------------------------------------------------------

def _load_cache():
    try:
        with open(CACHE_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def _save_cache(keys, data):
    try:
        os.makedirs(CACHE_DIR, exist_ok=True)
        cache = _load_cache()
        stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
        for key in keys:
            cache[key] = {"fetched_at": stamp, "data": data}
        with open(CACHE_PATH, "w", encoding="utf-8") as f:
            json.dump(cache, f, indent=2)
    except OSError:
        pass


def _from_cache(key, reason):
    entry = _load_cache().get(key)
    if not entry:
        return None
    result = dict(entry["data"])
    result["data_source"] = "cache"
    result["cached_at"] = entry["fetched_at"]
    result["note"] = f"Live fetch failed ({reason}); served from local cache."
    return result


# ----------------------------------------------------------
# HTTP helper
# ----------------------------------------------------------

def _get_json(url):
    req = urllib.request.Request(
        url,
        headers={"User-Agent": SEC_USER_AGENT, "Accept": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=HTTP_TIMEOUT) as resp:
        return json.loads(resp.read().decode("utf-8"))


# ----------------------------------------------------------
# SEC EDGAR helpers
# ----------------------------------------------------------

REVENUE_CONCEPTS = [
    "Revenues",
    "RevenueFromContractWithCustomerExcludingAssessedTax",
    "RevenueFromContractWithCustomerIncludingAssessedTax",
    "SalesRevenueNet",
]
NET_INCOME_CONCEPTS = ["NetIncomeLoss", "ProfitLoss"]
ASSET_CONCEPTS = ["Assets"]
LIABILITY_CONCEPTS = ["Liabilities"]


def _load_tickers():
    global _tickers_memo
    if _tickers_memo is None:
        raw = _get_json("https://www.sec.gov/files/company_tickers.json")
        _tickers_memo = list(raw.values())
    return _tickers_memo


def _unique_by_cik(companies):
    seen = set()
    unique = []
    for c in companies:
        if c["cik_str"] not in seen:
            seen.add(c["cik_str"])
            unique.append(c)
    return unique


def _match_companies(query):
    q = query.strip().lower()
    tickers = _load_tickers()

    exact = [
        c for c in tickers
        if c["ticker"].lower() == q or c["title"].lower() == q
    ]
    if exact:
        return _unique_by_cik(exact)[:1]

    partial = [c for c in tickers if q in c["title"].lower()]
    return _unique_by_cik(partial)[:5]


def _annual_series(us_gaap, concepts, is_duration):
    best = {}
    for concept in concepts:
        entries = us_gaap.get(concept, {}).get("units", {}).get("USD", [])
        for e in entries:
            if e.get("form") not in ("10-K", "10-K/A"):
                continue
            if is_duration:
                if not e.get("start"):
                    continue
                days = (
                    date.fromisoformat(e["end"])
                    - date.fromisoformat(e["start"])
                ).days
                if not 350 <= days <= 380:
                    continue
            end = e["end"]
            prev = best.get(end)
            if prev is None or e.get("filed", "") > prev.get("filed", ""):
                best[end] = {
                    "end": end,
                    "value": e["val"],
                    "fy": e.get("fy"),
                    "concept": concept,
                    "filed": e.get("filed", ""),
                }
    return best


def _latest_and_prior(series):
    if not series:
        return None, None
    latest_end = max(series)
    latest = series[latest_end]
    latest_date = date.fromisoformat(latest_end)
    prior = None
    for end, entry in series.items():
        gap = (latest_date - date.fromisoformat(end)).days
        if 350 <= gap <= 380:
            prior = entry
    return latest, prior


def _pct(numerator, denominator):
    if numerator is None or not denominator:
        return None
    return round(numerator / denominator * 100, 2)


@mcp.tool()
def get_public_company_financials(company_name: str) -> str:
    """
    Get real, public annual financials (revenue, revenue growth, net income,
    total assets and liabilities) for a publicly listed US company from SEC EDGAR.
    Accepts a company name or stock ticker. Use ONLY for real listed companies:
    synthetic CRM clients (e.g. Gringotts Bank, Cyberdyne Systems) will not
    be found here, and the two sources must never be merged into one record.
    """
    query_key = f"sec:{company_name.strip().lower()}"
    try:
        matches = _match_companies(company_name)

        if not matches:
            return json.dumps({
                "found": False,
                "message": f"No SEC-listed company matched '{company_name}'. "
                           "It may be private, synthetic, or spelled differently.",
            }, indent=2)

        if len(matches) > 1:
            return json.dumps({
                "found": False,
                "message": f"Multiple SEC companies match '{company_name}'. "
                           "Ask the user which one they mean.",
                "candidates": [
                    {"name": c["title"], "ticker": c["ticker"]} for c in matches
                ],
            }, indent=2)

        company = matches[0]
        cik = int(company["cik_str"])
        facts = _get_json(
            f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json"
        )
        us_gaap = facts.get("facts", {}).get("us-gaap", {})

        revenue, revenue_prior = _latest_and_prior(
            _annual_series(us_gaap, REVENUE_CONCEPTS, True)
        )
        income, _ = _latest_and_prior(
            _annual_series(us_gaap, NET_INCOME_CONCEPTS, True)
        )
        assets, _ = _latest_and_prior(
            _annual_series(us_gaap, ASSET_CONCEPTS, False)
        )
        liabilities, _ = _latest_and_prior(
            _annual_series(us_gaap, LIABILITY_CONCEPTS, False)
        )

        revenue_val = revenue["value"] if revenue else None
        prior_val = revenue_prior["value"] if revenue_prior else None
        income_val = income["value"] if income else None
        assets_val = assets["value"] if assets else None
        liabilities_val = liabilities["value"] if liabilities else None

        growth = None
        if revenue_val is not None and prior_val:
            growth = round((revenue_val - prior_val) / prior_val * 100, 2)

        result = {
            "found": True,
            "company": company["title"],
            "ticker": company["ticker"],
            "cik": cik,
            "fiscal_year_end": revenue["end"] if revenue else None,
            "revenue_usd": revenue_val,
            "revenue_prior_year_usd": prior_val,
            "revenue_growth_pct": growth,
            "net_income_usd": income_val,
            "net_margin_pct": _pct(income_val, revenue_val),
            "total_assets_usd": assets_val,
            "total_liabilities_usd": liabilities_val,
            "liabilities_to_assets_pct": _pct(liabilities_val, assets_val),
            "source": "SEC EDGAR XBRL company facts (public data)",
        }

        _save_cache(
            {
                query_key,
                f"sec:{company['ticker'].lower()}",
                f"sec:{company['title'].lower()}",
            },
            result,
        )

        result = dict(result)
        result["data_source"] = "live"
        return json.dumps(result, indent=2)

    except Exception as exc:
        cached = _from_cache(query_key, type(exc).__name__)
        if cached:
            return json.dumps(cached, indent=2)
        return json.dumps({
            "found": None,
            "error": f"Live lookup failed ({type(exc).__name__}) and no cached "
                     f"copy exists for '{company_name}'.",
        }, indent=2)


# ----------------------------------------------------------
# World Bank helpers
# ----------------------------------------------------------

COUNTRY_CODES = {
    "india": "IN",
    "usa": "US",
    "us": "US",
    "united states": "US",
    "uk": "GB",
    "united kingdom": "GB",
    "germany": "DE",
    "singapore": "SG",
    "australia": "AU",
    "uae": "AE",
    "united arab emirates": "AE",
}

INDICATORS = {
    "gdp_growth_pct": "NY.GDP.MKTP.KD.ZG",
    "inflation_pct": "FP.CPI.TOTL.ZG",
}


def _latest_world_bank_value(iso, indicator):
    url = (
        f"https://api.worldbank.org/v2/country/{iso}/indicator/{indicator}"
        "?format=json&per_page=10&mrv=5"
    )
    data = _get_json(url)
    rows = data[1] if len(data) > 1 and data[1] else []
    for row in rows:
        if row.get("value") is not None:
            return {"year": row["date"], "value": round(row["value"], 2)}
    return None


@mcp.tool()
def get_country_risk_indicators(country: str) -> str:
    """
    Get the latest public macro-economic indicators (GDP growth and inflation)
    for a country from the World Bank. Accepts the countries used in the CRM
    (India, USA, UK, Germany, Singapore, Australia, UAE) or a 2-letter ISO code.
    Use as context for country-level risk, not as a client-level risk score.
    """
    name = country.strip().lower()
    iso = COUNTRY_CODES.get(name)
    if iso is None and len(name) == 2:
        iso = name.upper()
    if iso is None:
        return json.dumps({
            "found": False,
            "message": f"Country '{country}' is not recognised. "
                       "Try a full name or a 2-letter ISO code.",
        }, indent=2)

    cache_key = f"wb:{iso}"
    try:
        result = {
            "found": True,
            "country": country.strip(),
            "iso_code": iso,
            "source": "World Bank Open Data (public data)",
        }
        for label, indicator in INDICATORS.items():
            result[label] = _latest_world_bank_value(iso, indicator)

        _save_cache([cache_key], result)
        result = dict(result)
        result["data_source"] = "live"
        return json.dumps(result, indent=2)

    except Exception as exc:
        cached = _from_cache(cache_key, type(exc).__name__)
        if cached:
            return json.dumps(cached, indent=2)
        return json.dumps({
            "found": None,
            "error": f"Live lookup failed ({type(exc).__name__}) and no cached "
                     f"copy exists for '{country}'.",
        }, indent=2)


if __name__ == "__main__":
    mcp.run()