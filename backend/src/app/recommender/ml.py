"""
The ml-recommender module contains all functions needed to update items and user profile
"""

from sentence_transformers import SentenceTransformer

model = SentenceTransformer(
    "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
)


def get_embedding(txt: str):
    return model.encode(txt).tolist()


if __name__ == "__main__":
    print(get_embedding("hello"))
