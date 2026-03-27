"""High-level RAG engine — initialisation + query interface."""

from __future__ import annotations

from loguru import logger

from app.ai.graph import RAGState, build_rag_graph
from app.ai.vector_store import vector_store_manager
from app.ai.document_loader import load_all_documents
from app.database import AsyncSessionLocal
from app.schemas.chatbot import ChatQueryResponse


class RAGEngine:
    """Orchestrates the full RAG lifecycle."""

    def __init__(self):
        self._graph = None
        self._initialized = False

    async def initialize(self) -> None:
        """Load vector store and build LangGraph pipeline."""
        await vector_store_manager.initialize()

        # Index documents if the store is empty
        if vector_store_manager.get_document_count() == 0:
            logger.info("Vector store empty — loading documents from DB")
            await self.reindex()

        self._graph = build_rag_graph()
        self._initialized = True
        logger.info("RAG engine fully initialised")

    async def reindex(self) -> int:
        """Re-build the vector index from the database."""
        async with AsyncSessionLocal() as db:
            docs = await load_all_documents(db)
        await vector_store_manager.rebuild_index(docs)
        return len(docs)

    async def query(self, user_query: str) -> ChatQueryResponse:
        """Run a user query through the LangGraph RAG pipeline."""
        if not self._initialized or self._graph is None:
            return ChatQueryResponse(
                answer="The AI assistant is still initialising. Please try again in a moment.",
                sources=[],
                intent="error",
                confidence=0.0,
            )

        initial_state: RAGState = {
            "query": user_query,
            "intent": "general",
            "documents": [],
            "response": "",
            "sources": [],
            "confidence": 0.0,
        }

        try:
            result = await self._graph.ainvoke(initial_state)
            return ChatQueryResponse(
                answer=result["response"],
                sources=result.get("sources", []),
                intent=result.get("intent", "general"),
                confidence=result.get("confidence", 0.0),
            )
        except Exception as e:
            logger.error("RAG pipeline error: {}", e)
            return ChatQueryResponse(
                answer="Sorry, I encountered an error processing your query. Please try again.",
                sources=[],
                intent="error",
                confidence=0.0,
            )


rag_engine = RAGEngine()