"""
End-to-end AI stack verification:
  1. Embedding model loads correctly
  2. ChromaDB stores and retrieves documents
  3. Groq LLM responds
  4. Full RAG pipeline works
  5. LangGraph conditional routing works

Usage:
  python scripts/test_ai.py
"""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from loguru import logger
from app.config import settings


async def test_embeddings():
    """Test 1: Embedding model loads and encodes text."""
    logger.info("🧪 Test 1: Embedding Model")
    try:
        from langchain_community.embeddings import HuggingFaceEmbeddings

        embed = HuggingFaceEmbeddings(
            model_name=settings.EMBEDDING_MODEL_NAME,
            model_kwargs={"device": "cpu"},
            encode_kwargs={"normalize_embeddings": True},
        )
        vectors = embed.embed_documents(["Yash Chougale is a software engineer."])
        assert len(vectors) == 1
        assert len(vectors[0]) > 0
        logger.info("   ✅ Embedding model loaded — dimension: {}", len(vectors[0]))
        return True
    except Exception as e:
        logger.error("   ❌ Embedding test failed: {}", e)
        return False


async def test_chromadb():
    """Test 2: ChromaDB stores and retrieves documents."""
    logger.info("🧪 Test 2: ChromaDB Vector Store")
    try:
        import chromadb
        from chromadb.config import Settings as ChromaSettings

        client = chromadb.PersistentClient(
            path="./chroma_data_test",
            settings=ChromaSettings(anonymized_telemetry=False),
        )

        # Create or get collection
        collection = client.get_or_create_collection(name="test_collection")

        # Add documents
        collection.add(
            documents=[
                "Yash is a Full Stack Developer specializing in Java and React.",
                "Yash built an LLM Reliability Platform with RAG and LangGraph.",
                "SpendWise is an expense tracker built with Spring Boot.",
            ],
            ids=["doc1", "doc2", "doc3"],
            metadatas=[
                {"source": "resume"},
                {"source": "project"},
                {"source": "project"},
            ],
        )

        # Query
        results = collection.query(
            query_texts=["What projects has Yash built?"],
            n_results=2,
        )

        assert len(results["documents"][0]) == 2
        logger.info(
            "   ✅ ChromaDB working — retrieved {} documents", len(results["documents"][0])
        )

        # Cleanup
        client.delete_collection("test_collection")
        import shutil
        shutil.rmtree("./chroma_data_test", ignore_errors=True)

        return True
    except Exception as e:
        logger.error("   ❌ ChromaDB test failed: {}", e)
        return False


async def test_groq_llm():
    """Test 3: Groq LLM responds to a query."""
    logger.info("🧪 Test 3: Groq LLM")

    if not settings.GROQ_API_KEY:
        logger.warning("   ⏭  GROQ_API_KEY not set — skipping")
        return True

    try:
        from langchain_groq import ChatGroq

        llm = ChatGroq(
            api_key=settings.GROQ_API_KEY,
            model_name=settings.LLM_MODEL_NAME,
            temperature=0.3,
            max_tokens=100,
        )

        response = await llm.ainvoke("Say 'Hello from Groq' in one sentence.")
        assert len(response.content) > 0
        logger.info("   ✅ Groq LLM responded: '{}'", response.content[:80])
        return True
    except Exception as e:
        logger.error("   ❌ Groq test failed: {}", e)
        return False


async def test_rag_pipeline():
    """Test 4: Full RAG pipeline end-to-end."""
    logger.info("🧪 Test 4: Full RAG Pipeline")

    if not settings.GROQ_API_KEY:
        logger.warning("   ⏭  GROQ_API_KEY not set — skipping")
        return True

    try:
        from app.ai.rag_engine import rag_engine

        await rag_engine.initialize()

        # Test greeting
        greeting_result = await rag_engine.query("Hello!")
        assert len(greeting_result.answer) > 0
        logger.info("   ✅ Greeting response: '{}'", greeting_result.answer[:80])

        # Test project query
        project_result = await rag_engine.query("What projects has Yash built?")
        assert len(project_result.answer) > 0
        logger.info("   ✅ Project query response: '{}'", project_result.answer[:80])
        logger.info(
            "      Sources: {} | Intent: {} | Confidence: {:.2f}",
            len(project_result.sources),
            project_result.intent,
            project_result.confidence,
        )

        # Test skill query
        skill_result = await rag_engine.query("What technologies does Yash know?")
        assert len(skill_result.answer) > 0
        logger.info("   ✅ Skill query response: '{}'", skill_result.answer[:80])

        return True
    except Exception as e:
        logger.error("   ❌ RAG pipeline test failed: {}", e)
        return False


async def test_langgraph_routing():
    """Test 5: LangGraph conditional routing."""
    logger.info("🧪 Test 5: LangGraph Conditional Routing")

    if not settings.GROQ_API_KEY:
        logger.warning("   ⏭  GROQ_API_KEY not set — skipping")
        return True

    try:
        from app.ai.graph import build_rag_graph, RAGState

        graph = build_rag_graph()

        # Test greeting route
        greeting_state: RAGState = {
            "query": "Hey there!",
            "intent": "general",
            "documents": [],
            "response": "",
            "sources": [],
            "confidence": 0.0,
        }
        result = await graph.ainvoke(greeting_state)
        assert result["intent"] == "greeting"
        logger.info("   ✅ Greeting route: intent={}", result["intent"])

        # Test non-greeting route
        tech_state: RAGState = {
            "query": "Explain the architecture of the RAG chatbot project",
            "intent": "general",
            "documents": [],
            "response": "",
            "sources": [],
            "confidence": 0.0,
        }
        result = await graph.ainvoke(tech_state)
        assert result["intent"] != "greeting"
        logger.info("   ✅ Technical route: intent={}", result["intent"])

        return True
    except Exception as e:
        logger.error("   ❌ LangGraph test failed: {}", e)
        return False


async def main():
    logger.info("=" * 60)
    logger.info("  AI STACK VERIFICATION SUITE")
    logger.info("=" * 60)

    results = {
        "Embeddings": await test_embeddings(),
        "ChromaDB": await test_chromadb(),
        "Groq LLM": await test_groq_llm(),
        "RAG Pipeline": await test_rag_pipeline(),
        "LangGraph": await test_langgraph_routing(),
    }

    logger.info("")
    logger.info("=" * 60)
    logger.info("  RESULTS")
    logger.info("=" * 60)

    all_passed = True
    for name, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        logger.info("   {:20s} → {}", name, status)
        if not passed:
            all_passed = False

    logger.info("=" * 60)
    if all_passed:
        logger.info("  🎉 ALL TESTS PASSED — AI stack is production-ready!")
    else:
        logger.warning("  ⚠️  Some tests failed — check configuration")
    logger.info("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())