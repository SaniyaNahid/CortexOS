
from google import genai

from app.core.config import settings


# Gemini embedding model
EMBEDDING_MODEL = "gemini-embedding-2"

# Expected embedding dimensions
EMBEDDING_DIMENSIONS = 3072


def generate_embedding(text: str) -> list[float]:
    """
    Generate a 3072-dimensional embedding using Gemini.

    Args:
        text: Text to convert into an embedding.

    Returns:
        A list containing 3072 floating-point values.
    """

    if not text or not text.strip():
        raise ValueError("Text cannot be empty.")

    client = genai.Client(
        api_key=settings.GEMINI_API_KEY
    )

    result = client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=text.strip(),
        config={
            "output_dimensionality": EMBEDDING_DIMENSIONS
        }
    )

    if not result.embeddings:
        raise RuntimeError("Gemini returned an empty embedding.")

    embedding = result.embeddings[0].values

    if len(embedding) != EMBEDDING_DIMENSIONS:
        raise RuntimeError(
            f"Expected {EMBEDDING_DIMENSIONS} dimensions, "
            f"but received {len(embedding)}."
        )

    return embedding
