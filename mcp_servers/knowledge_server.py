import os
import sys
import glob
import json

os.environ["ANONYMIZED_TELEMETRY"] = "False"
os.environ["CHROMA_TELEMETRY_IMPL"] = "none"

_real_stdout = sys.stdout
sys.stdout = sys.stderr

try:
    import chromadb
    from mcp.server import MCPServer
except Exception as e:
    sys.stdout = _real_stdout
    print(f"Import failed: {e}", file=sys.stderr)
    raise

mcp = MCPServer("KnowledgeServer")

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "generated_dataset", "chroma_db")
PROPOSALS_DIR = os.path.join(BASE_DIR, "generated_dataset", "data", "proposals")

_collection = None
_chroma_ok = False

try:
    chroma_client = chromadb.PersistentClient(path=DB_PATH)
    _collection = chroma_client.get_or_create_collection(name="past_proposals")
    if _collection.count() > 0:
        _chroma_ok = True
except Exception as e:
    print(f"ChromaDB init fallback: {e}", file=sys.stderr)
    _chroma_ok = False

# Restore stdout for MCP stdio JSON-RPC
sys.stdout = _real_stdout


def _fallback_search(query: str, top_k: int = 3) -> str:
    """Simple keyword search over the 150 .txt proposals if ChromaDB is unavailable."""
    tokens = [t.lower() for t in query.split() if len(t) > 2]
    scored = []

    for path in glob.glob(os.path.join(PROPOSALS_DIR, "*.txt")):
        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                text = f.read()
        except OSError:
            continue

        lower = text.lower()
        score = sum(lower.count(tok) for tok in tokens)
        # Boost exact filename or client name match
        fname = os.path.basename(path).lower()
        score += sum(3 for tok in tokens if tok in fname)

        if score > 0:
            scored.append((score, fname, text))

    scored.sort(key=lambda x: x[0], reverse=True)

    if not scored:
        return "No relevant past proposals found."

    out = []
    for _, fname, text in scored[:top_k]:
        out.append(f"Source Document ({fname}):\n{text}")
    return "\n\n---\n\n".join(out)


@mcp.tool()
def search_past_proposals(query: str) -> str:
    """
    Search past RFP proposals and documents using semantic search.
    Example input: query="What discount did we offer Cyberdyne Systems?"
    """
    if _chroma_ok and _collection is not None:
        try:
            results = _collection.query(
                query_texts=[query],
                n_results=3,
            )
            if results.get("documents") and len(results["documents"][0]) > 0:
                output = []
                for i in range(len(results["documents"][0])):
                    doc = results["documents"][0][i]
                    source = results["metadatas"][0][i].get("source", "Unknown")
                    output.append(f"Source Document ({source}):\n{doc}")
                return "\n\n---\n\n".join(output)
        except Exception as e:
            print(f"Chroma query failed, using fallback: {e}", file=sys.stderr)

    return _fallback_search(query)


if __name__ == "__main__":
    mcp.run()