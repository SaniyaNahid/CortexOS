from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.dependencies.auth import get_current_user
from app.rag.schemas import RAGQuery, RAGContext, RAGAnswer
from app.rag.service import RAGService


router = APIRouter(
    prefix="/rag",
    tags=["RAG"]
)


@router.post(
    "/retrieve",
    response_model=list[RAGContext]
)
def retrieve_context(
    request: RAGQuery,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    try:
        chunks = RAGService.retrieve_context(
            db=db,
            query=request.query,
            limit=request.limit
        )

        return [
            RAGContext(
                chunk_id=chunk.id,
                document_id=chunk.document_id,
                chunk_index=chunk.chunk_index,
                content=chunk.content
            )
            for chunk in chunks
        ]

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )


@router.post(
    "/query",
    response_model=RAGAnswer
)
def rag_query(
    request: RAGQuery,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    try:
        chunks = RAGService.retrieve_context(
            db=db,
            query=request.query,
            limit=request.limit
        )

        answer = RAGService.generate_answer(
            query=request.query,
            chunks=chunks
        )

        return RAGAnswer(
            answer=answer
        )

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    except RuntimeError as e:
        raise HTTPException(
            status_code=503,
            detail=str(e)
  )

