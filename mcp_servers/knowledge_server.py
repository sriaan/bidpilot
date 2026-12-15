from mcp.server import MCPServer
import chromadb
import os

mcp = MCPServer("KnowledgeServer")

# Point to the new generated ChromaDB folder
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
db_path = os.path.join(BASE_DIR, 'generated_dataset', 'chroma_db')

chroma_client = chromadb.PersistentClient(path=db_path)
collection = chroma_client.get_or_create_collection(name="past_proposals")

@mcp.tool()
def search_past_proposals(query: str) -> str:
    """
    Search past RFP proposals and documents using semantic search to find how things were phrased or what was offered.
    Example input: query="What discount did we offer Cyberdyne?"
    """
    # Increase to 3 results to give the agent more context from the 150 docs
    results = collection.query(
        query_texts=[query],
        n_results=3 
    )
    
    if results['documents'] and len(results['documents'][0]) > 0:
        output = []
        for i in range(len(results['documents'][0])):
            doc = results['documents'][0][i]
            source = results['metadatas'][0][i].get('source', 'Unknown')
            output.append(f"Source Document ({source}):\n{doc}")
        return "\n\n---\n\n".join(output)
    else:
        return "No relevant past proposals found."

if __name__ == "__main__":
    mcp.run()