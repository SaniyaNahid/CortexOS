from sqlalchemy.orm import Session
from google import genai
from google.genai import errors

from app.core.config import settings
from app.processing.embedding import generate_embedding
from app.search.repository import SearchRepository


RAG_MODELS = [
    "gemini-3.8-flash",
    "gemini-3.8-flash-lite",
]


class RAGService:

    @staticmethod
    def retrieve_context(
        db: Session,
        query: str,
        limit: int = 5
    ):
        if not query or not query.strip():
            raise ValueError("Query cannot be empty.")

        query_embedding = generate_embedding(query)

        chunks = SearchRepository.semantic_search(
            db,
            query_embedding,
            limit
        )

        return chunks

    @staticmethod
    def generate_answer(
        query: str,
        chunks
    ):
        if not query or not query.strip():
            raise ValueError("Query cannot be empty.")

        if not chunks:
            return "I could not find relevant information in the available documents."

        context_parts = []

        for index, chunk in enumerate(chunks, start=1):
            context_parts.append(
                f"[Source {index}]\n{chunk.content}"
            )

        context = "\n\n".join(context_parts)

        prompt = f"""
You are CortexOS, an enterprise knowledge assistant.

Answer the user's question using ONLY the provided context.

If the context does not contain enough information to answer the question,
clearly say that the available documents do not provide enough information.

Do not invent facts.
Do not use outside knowledge.

User question:
{query}

Retrieved context:
{context}

Provide a clear and concise answer.
"""

        client = genai.Client(
            api_key=settings.GEMINI_API_KEY
        )

        last_error = None

        for model in RAG_MODELS:
            try:
                response = client.models.generate_content(
                    model=model,
                    contents=prompt
                )

                if response.text:
                    return response.text

            except errors.ServerError as e:
                last_error = e
                continue

        if last_error:
            raise RuntimeError(
                "The AI generation service is temporarily unavailable. "
                "Please try again later."
            )

        raise RuntimeError(
            "The AI model did not return a response."
        )