from openai import OpenAI
from dotenv import load_dotenv
import os
import numpy as np

load_dotenv()

client = OpenAI(
    base_url = os.getenv("BASE_URL"),
    api_key = os.getenv("API_KEY"),
)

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

def get_embedding(text):
    response = client.embeddings.create(
        model = os.getenv("EMBED_MODEL"),
        input = text
    )
    
    return response.data[0].embedding


text1 = "Python is a Programming Language"
text2 = "Python is used to write AI related code"
text3 = "I Love Narendra Modi"

embedding_1 = get_embedding(text1)
embedding_2 = get_embedding(text2)
embedding_3 = get_embedding(text3)

similarity_12 = cosine_similarity(embedding_1, embedding_2)
similarity_13 = cosine_similarity(embedding_1, embedding_3)
similarity_23 = cosine_similarity(embedding_2, embedding_3)

print(f"Similarity between text1 and text2: {similarity_12}")
print(f"Similarity between text1 and text3: {similarity_13}")
print(f"Similarity between text2 and text3: {similarity_23}")
