import os
import chromadb
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY"),
)
EMBEDDING_MODEL = os.getenv("EMBED_MODEL")

def get_embedding(text):
    response = client.embeddings.create(
        model=EMBEDDING_MODEL,
        input=text
    )
    
    return response.data[0].embedding

chunks = {
    "c1": "Leave Policy - Maternity Leave\nMaternity leave is 26 weeks of paid leave for the first two children.",
    "c2": "Medical Policy - Maternity Cover\nHospitalization for childbirth is covered up to 75,000 rupees.",
    "c3": "Travel Expense - Reimbursement\nSubmit expense claims within 30 days of the trip. Approved claims are reimbursed within 7 working days.",
    "c4": "Tech Docs - Deployment Windows\nProduction deployments are allowed on Tuesdays and Thursdays between 11 AM and 4 PM.",
}

ids = list(chunks.keys())
documents = list(chunks.values())
embeddings = []
for doc in documents:
    embedding = get_embedding(doc)
    embeddings.append(embedding)

# chroma = chromadb.Client()
chroma = chromadb.PersistentClient(path = "./chormadb_storage")

# creating a chromadb collection
# zorvex_collection = chroma.create_collection(
#     name = "zorvex_collection",
#     configuration = {
#         "hnsw" : {
#             "space" : "cosine"
#         }
#     }
# )
zorvex_collection = chroma.get_or_create_collection(
    name = "zorvex_collection",
    configuration = {
        "hnsw" : {
            "space" : "cosine"
        }
    }
)

# zorvex_collection.add(
#     ids = ids,
#     documents = documents,
#     embeddings = embeddings
# )

# it updates the existing documents with if change is neeed
zorvex_collection.upsert(
    ids = ids,
    documents = documents,
    embeddings = embeddings
)

query = "When is the production deployment allowed?"
query_embedding = get_embedding(query)

result = zorvex_collection.query(
    query_embeddings = [query_embedding],
    n_results = 1
)

print(result["documents"][0])
print("distance: ", result["distances"][0])


## using our embedding model for query search