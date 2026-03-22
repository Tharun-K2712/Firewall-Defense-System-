from sentence_transformers import SentenceTransformer
import json
import faiss
import numpy as np

model = SentenceTransformer('all-MiniLM-L6-v2')

with open("attack_knowledge.json") as f:
    data = json.load(f)

texts = [d["description"] for d in data]
embeddings = model.encode(texts)

index = faiss.IndexFlatL2(len(embeddings[0]))
index.add(np.array(embeddings))

faiss.write_index(index, "attack_index.faiss")
