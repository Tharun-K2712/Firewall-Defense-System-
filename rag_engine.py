import faiss
import json
import numpy as np
from sentence_transformers import SentenceTransformer

model = SentenceTransformer('all-MiniLM-L6-v2')
index = faiss.read_index("attack_index.faiss")

with open("attack_knowledge.json") as f:
    knowledge = json.load(f)

def retrieve_knowledge(query):
    q_emb = model.encode([query])
    _, idx = index.search(np.array(q_emb), 1)
    return knowledge[idx[0][0]]
