import chromadb
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# Point to the new generated dataset folder
db_path = os.path.join(BASE_DIR, 'generated_dataset', 'chroma_db')
proposals_dir = os.path.join(BASE_DIR, 'generated_dataset', 'data', 'proposals')

chroma_client = chromadb.PersistentClient(path=db_path)

# Delete old collection to start fresh
try:
    chroma_client.delete_collection(name="past_proposals")
except Exception:
    pass

collection = chroma_client.create_collection(name="past_proposals")

docs, metadatas, ids = [], [], []

print("Ingesting documents into ChromaDB...")
# Read all 150 txt files
for filename in os.listdir(proposals_dir):
    if filename.endswith(".txt"):
        file_path = os.path.join(proposals_dir, filename)
        with open(file_path, 'r', encoding='utf-8') as file:
            docs.append(file.read())
            metadatas.append({"source": filename})
            ids.append(f"doc_{filename}")

# Add to Chroma in batches to prevent memory issues
batch_size = 50
for i in range(0, len(docs), batch_size):
    collection.add(
        documents=docs[i:i+batch_size],
        metadatas=metadatas[i:i+batch_size],
        ids=ids[i:i+batch_size]
    )

print(f"✅ Vector DB updated. Total documents: {collection.count()}")