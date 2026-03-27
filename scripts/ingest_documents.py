"""
Manual document ingestion into the RAG vector store.

Usage:
  python scripts/ingest_documents.py                    — Ingest from DB
  python scripts/ingest_documents.py --file resume.txt  — Ingest a text file
  python scripts/ingest_documents.py --rebuild          — Full rebuild
"""

from __future__ import annotations

import asyncio
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from loguru import logger
from langchain.schema import Document

from app.ai.vector_store import vector_store_manager
from app.ai.document_loader import load_all_documents
from app.database import AsyncSessionLocal


async def ingest_from_database():
    """Load all portfolio data from DB and index it."""
    logger.info("📥 Loading documents from database...")

    await vector_store_manager.initialize()

    async with AsyncSessionLocal() as db:
        docs = await load_all_documents(db)

    if not docs:
        logger.warning("   No documents found in database. Run seed first.")
        return

    logger.info("   Found {} documents", len(docs))

    await vector_store_manager.rebuild_index(docs)
    logger.info("   ✅ Indexed {} documents into ChromaDB", len(docs))
    logger.info(
        "   Collection size: {} documents",
        vector_store_manager.get_document_count(),
    )


async def ingest_file(filepath: str):
    """Ingest a single text file into the vector store."""
    path = Path(filepath)
    if not path.exists():
        logger.error("   File not found: {}", filepath)
        return

    await vector_store_manager.initialize()

    content = path.read_text(encoding="utf-8")
    doc = Document(
        page_content=content,
        metadata={
            "source": "file",
            "type": "custom",
            "title": path.stem,
            "filename": path.name,
        },
    )

    ids = await vector_store_manager.add_documents([doc])
    logger.info("   ✅ Ingested file '{}' — ID: {}", path.name, ids[0])


async def show_index_stats():
    """Show current vector index statistics."""
    await vector_store_manager.initialize()

    count = vector_store_manager.get_document_count()
    logger.info("📊 Vector Store Stats")
    logger.info("   Collection: {}", vector_store_manager.COLLECTION_NAME)
    logger.info("   Documents:  {}", count)
    logger.info("   Persist:    {}", vector_store_manager._chroma_client._identifier if vector_store_manager._chroma_client else "N/A")


async def test_retrieval(query: str):
    """Run a test similarity search."""
    await vector_store_manager.initialize()

    logger.info("🔍 Test Query: '{}'", query)
    docs = await vector_store_manager.similarity_search(query, k=3)

    for i, doc in enumerate(docs, 1):
        logger.info(
            "   [{}] (type={}) {}",
            i,
            doc.metadata.get("type", "?"),
            doc.page_content[:120].replace("\n", " "),
        )


async def main():
    parser = argparse.ArgumentParser(description="RAG Document Ingestion")
    parser.add_argument("--rebuild", action="store_true", help="Rebuild from DB")
    parser.add_argument("--file", type=str, help="Ingest a text file")
    parser.add_argument("--stats", action="store_true", help="Show index stats")
    parser.add_argument("--query", type=str, help="Test similarity search")
    args = parser.parse_args()

    if args.file:
        await ingest_file(args.file)
    elif args.stats:
        await show_index_stats()
    elif args.query:
        await test_retrieval(args.query)
    else:
        await ingest_from_database()


if __name__ == "__main__":
    asyncio.run(main())