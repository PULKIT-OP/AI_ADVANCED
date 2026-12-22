import os
from dotenv import load_dotenv
from openai import OpenAI
import numpy as np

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


# Adding embeddings to the documents
def add_embeddings(documents):
    for doc in documents:
        vector = get_embedding(doc["text"])
        doc["vector"] = vector
        
    return documents


## now search method 
def search(query, documents, top_k = 3):
    query_vector = get_embedding(query)
    
    results = []
    
    for doc in documents:
        score = cosine_similarity(query_vector, doc["vector"])
        results.append({
            "score" : score,
            "source" : doc["source"],
            "size" : len(doc["text"]),
        })

    results.sort(key = lambda rec:rec["score"], reverse = True)
    return results[:top_k]



## Testing out the methods
def test(user_query, documents, top_k = 3):
    print(f"\nUser Query: {user_query}\n")
    results = search(user_query, documents, top_k)
    
    for r in results:
        print(f" {r['score']:.4f} - {r['source']} - {r['size']} characters")



documents = load_documents()
documents = add_embeddings(documents)

print(f"We have embedded {len(documents)} documents in the knowledge base.\n")

user_query = "How many days off will I get for Maternity leave?"

test(user_query, documents, top_k = 3)


## NO CHUNKING DONE