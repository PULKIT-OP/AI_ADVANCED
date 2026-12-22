import os
from dotenv import load_dotenv
from openai import OpenAI
import numpy as np
import json

load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY"),
)

EMBED_MODEL = os.getenv("EMBED_MODEL")
KB_FOLDER = os.getenv("KB_FOLDER")

## Previously made methods

## getting the cosine similarity between two vectors
def cosine_similarity(vec1, vec2):
    # Convert lists to numpy arrays if they are not already
    vec1 = np.array(vec1)
    vec2 = np.array(vec2)
    
    # Calculate the dot product and norms
    dot_product = np.dot(vec1, vec2)
    norm_vec1 = np.linalg.norm(vec1)
    norm_vec2 = np.linalg.norm(vec2)
    
    # Avoid division by zero
    if norm_vec1 == 0 or norm_vec2 == 0:
        return 0.0
    
    # Calculate cosine similarity
    similarity = dot_product / (norm_vec1 * norm_vec2)
    
    return similarity

# generating embeddings
def get_embedding(text):
    response = client.embeddings.create(
        model=EMBED_MODEL,
        input=text
    )
    
    return response.data[0].embedding


## loading the documents
def load_documents(folder = KB_FOLDER):
    documents = []
    
    for filename in sorted(os.listdir(folder)):
        if not filename.endswith(".txt"):
            continue
        
        path = os.path.join(folder, filename)
        with open(path, "r", encoding="utf-8") as f:
            documents.append({
                "source" : filename,
                "text" : f.read()
            })
            
    return documents

# takes one file and create multiple chunks from it
def chunk_document(document):
    chunks = []
    chunk_id = 0
    for part in document["text"].split("\n\n"):
        part = part.strip()
        if part:
            chunks.append({
                "source" : document["source"],
                "chunk_id" : chunk_id,
                "text" : part
            })
            chunk_id += 1

    return chunks


def create_chunk():
    documents = load_documents()
    chunks = []
    
    for doc in documents:
        chunks.extend(chunk_document(doc))
    
    return chunks


# Adding embeddings to the chunks
def add_embeddings(chunks):
    for chunk in chunks:
        vector = get_embedding(chunk["text"])
        chunk["vector"] = vector
        
    return chunks


## now search method 
def search(query, chunks, top_k = 3):
    query_vector = get_embedding(query)
    
    results = []
    
    for chunk in chunks:
        score = cosine_similarity(query_vector, chunk["vector"])
        results.append({
            "score" : score,
            "source" : chunk["source"],
            "chunk_id" : chunk["chunk_id"],
            "text" : chunk["text"],
            "size" : len(chunk["text"]),
        })

    results.sort(key = lambda rec:rec["score"], reverse = True)
    return results[:top_k]


def load_vector_db():
    with open(os.getenv("VECTOR_STORE_FILE"), "r", encoding="utf-8") as f:
        return json.load(f)


def save_vector_db(chunks):
    with open(os.getenv("VECTOR_STORE_FILE"), "w", encoding="utf-8") as f:
        json.dump(chunks, f, indent = 4)

## Testing out the methods
def test(user_query, chunks, top_k = 3):
    print(f"\nUser Query: {user_query}\n")
    results = search(user_query, chunks, top_k)
    
    for r in results:
        print(f" {r['score']:.4f} - {r['source']} - {r['chunk_id']} - {r['size']} characters")

chunks = []
if os.path.exists(os.getenv("VECTOR_STORE_FILE")):
    chunks = load_vector_db()
    print(f"Loaded {len(chunks)} chunks from the vector store.\n")
else:
    print("No existing vector store found. Creating a new one.\n")
    chunks = create_chunk()
    chunks = add_embeddings(chunks)
    save_vector_db(chunks)
    print(f"Created and saved {len(chunks)} chunks to the vector store.\n")

user_query = "What are the benefits of Maternity leave?"

test(user_query, chunks, top_k = 3)



## chunking done