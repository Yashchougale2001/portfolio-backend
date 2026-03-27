"""ChromaDB vector store wrapper with sentence-transformer embeddings."""

from __future__ import annotations

from typing import Any

import chromadb
from chromadb.config import Settings as ChromaSettings
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain.schema import Document
from loguru import logger

from app.config import settings


class VectorStoreManager:
    """Manages ChromaDB collection lifecycle and queries."""

    COLLECTION_NAME = "portfolio_knowledge"

    def __init__(self):
        self._embedding_fn: HuggingFaceEmbeddings | None = None
        self._chroma_client: chromadb.ClientAPI | None = None
        self._vectorstore: Chroma | None = None

    async def initialize(self) -> None:
        """Load embedding model and connect to ChromaDB."""
        logger.info("Loading embedding model: {}", settings.EMBEDDING_MODEL_NAME)

        self._embedding_fn = HuggingFaceEmbeddings(
            model_name=settings.EMBEDDING_MODEL_NAME,
            model_kwargs={"device": "cpu"},
            encode_kwargs={"normalize_embeddings": True},
        )

        self._chroma_client = chromadb.PersistentClient(
            path=settings.CHROMA_PERSIST_DIR,
            settings=ChromaSettings(anonymized_telemetry=False),
        )

        self._vectorstore = Chroma(
            client=self._chroma_client,
            collection_name=self.COLLECTION_NAME,
            embedding_function=self._embedding_fn,
        )

        logger.info(
            "ChromaDB ready — collection '{}' has {} documents",
            self.COLLECTION_NAME,
            self._vectorstore._collection.count(),
        )

    @property
    def vectorstore(self) -> Chroma:
        if self._vectorstore is None:
            raise RuntimeError("Vector store not initialised. Call initialize() first.")
        return self._vectorstore

    async def add_documents(
        self,
        documents: list[Document],
        ids: list[str] | None = None,
    ) -> list[str]:
        """Embed and store documents."""
        added_ids = self.vectorstore.add_documents(documents, ids=ids)
        logger.info("Added {} documents to vector store", len(documents))
        return added_ids

    async def similarity_search(
        self,
        query: str,
        k: int = 5,
        filter_dict: dict[str, Any] | None = None,
    ) -> list[Document]:
        """Return the top-k most relevant documents."""
        kwargs: dict = {"k": k}
        if filter_dict:
            kwargs["filter"] = filter_dict
        return self.vectorstore.similarity_search(query, **kwargs)

    async def delete_by_ids(self, ids: list[str]) -> None:
        """Remove documents by their IDs."""
        self.vectorstore._collection.delete(ids=ids)

    async def rebuild_index(self, documents: list[Document]) -> None:
        """Drop and re-create the collection from scratch."""
        if self._chroma_client:
            try:
                self._chroma_client.delete_collection(self.COLLECTION_NAME)
            except Exception:
                pass

        self._vectorstore = Chroma(
            client=self._chroma_client,
            collection_name=self.COLLECTION_NAME,
            embedding_function=self._embedding_fn,
        )

        if documents:
            self.vectorstore.add_documents(documents)
            logger.info("Rebuilt index with {} documents", len(documents))

    def get_document_count(self) -> int:
        return self.vectorstore._collection.count()


vector_store_manager = VectorStoreManager()