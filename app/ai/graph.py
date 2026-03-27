"""LangGraph-based RAG pipeline with query classification and conditional routing."""

from __future__ import annotations

from typing import Any, TypedDict

from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, END
from loguru import logger

from app.config import settings


# ── State schema ──
class RAGState(TypedDict):
    query: str
    intent: str            # greeting | technical | project | general
    documents: list[dict]
    response: str
    sources: list[dict]
    confidence: float


# ── Prompts ──
CLASSIFIER_PROMPT = ChatPromptTemplate.from_messages([
    (
        "system",
        "You are a query classifier for Yash Chougale's developer portfolio. "
        "Classify the user query into one of: greeting, project, skill, experience, technical, general. "
        "Respond with ONLY the classification word.",
    ),
    ("human", "{query}"),
])

RAG_PROMPT = ChatPromptTemplate.from_messages([
    (
        "system",
        "You are an AI assistant for Yash Chougale's developer portfolio. "
        "Answer the user's question based ONLY on the following context. "
        "Be concise, professional, and helpful. "
        "If the context doesn't contain enough information, say so honestly.\n\n"
        "Context:\n{context}",
    ),
    ("human", "{query}"),
])

GREETING_PROMPT = ChatPromptTemplate.from_messages([
    (
        "system",
        "You are a friendly AI assistant on Yash Chougale's portfolio website. "
        "Yash is a Software Engineer / Full Stack Developer skilled in Java, Spring Boot, "
        "React.js, Python, FastAPI, and AI/ML. He is currently a Trainee Engineer (AI) at Cumulus Systems. "
        "Respond warmly to the greeting and briefly introduce what you can help with.",
    ),
    ("human", "{query}"),
])


def _get_llm() -> ChatGroq:
    return ChatGroq(
        api_key=settings.GROQ_API_KEY,
        model_name=settings.LLM_MODEL_NAME,
        temperature=0.3,
        max_tokens=1024,
    )


# ── Node functions ──
async def classify_query(state: RAGState) -> RAGState:
    """Determine the intent of the user's query."""
    try:
        llm = _get_llm()
        chain = CLASSIFIER_PROMPT | llm
        result = await chain.ainvoke({"query": state["query"]})
        intent = result.content.strip().lower()
        valid_intents = {"greeting", "project", "skill", "experience", "technical", "general"}
        if intent not in valid_intents:
            intent = "general"
    except Exception as e:
        logger.warning("Classification failed: {}", e)
        intent = "general"

    return {**state, "intent": intent}


async def handle_greeting(state: RAGState) -> RAGState:
    """Respond to greetings without RAG retrieval."""
    try:
        llm = _get_llm()
        chain = GREETING_PROMPT | llm
        result = await chain.ainvoke({"query": state["query"]})
        return {
            **state,
            "response": result.content,
            "sources": [],
            "confidence": 0.95,
        }
    except Exception as e:
        return {
            **state,
            "response": (
                "Hey there! 👋 I'm Yash's AI assistant. I can tell you about his projects, "
                "skills, experience, and more. What would you like to know?"
            ),
            "sources": [],
            "confidence": 0.9,
        }


async def retrieve_documents(state: RAGState) -> RAGState:
    """Fetch relevant documents from the vector store."""
    from app.ai.vector_store import vector_store_manager

    try:
        docs = await vector_store_manager.similarity_search(
            state["query"], k=5
        )
        doc_dicts = [
            {
                "content": doc.page_content,
                "metadata": doc.metadata,
            }
            for doc in docs
        ]
        return {**state, "documents": doc_dicts}
    except Exception as e:
        logger.error("Retrieval failed: {}", e)
        return {**state, "documents": []}


async def generate_response(state: RAGState) -> RAGState:
    """Generate answer using retrieved context."""
    docs = state.get("documents", [])
    context = "\n\n---\n\n".join(d["content"] for d in docs) if docs else "No context available."

    try:
        llm = _get_llm()
        chain = RAG_PROMPT | llm
        result = await chain.ainvoke({"context": context, "query": state["query"]})
        sources = [
            {"title": d["metadata"].get("title", ""), "type": d["metadata"].get("type", "")}
            for d in docs
            if d.get("metadata")
        ]
        # Deduplicate sources
        seen = set()
        unique_sources = []
        for s in sources:
            key = (s["title"], s["type"])
            if key not in seen:
                seen.add(key)
                unique_sources.append(s)

        return {
            **state,
            "response": result.content,
            "sources": unique_sources,
            "confidence": min(0.95, 0.5 + len(docs) * 0.1),
        }
    except Exception as e:
        logger.error("Generation failed: {}", e)
        return {
            **state,
            "response": "I'm having trouble generating a response right now. Please try again.",
            "sources": [],
            "confidence": 0.0,
        }


def _route_by_intent(state: RAGState) -> str:
    """Conditional edge: skip retrieval for greetings."""
    if state.get("intent") == "greeting":
        return "handle_greeting"
    return "retrieve"


def build_rag_graph() -> Any:
    """Construct and compile the LangGraph RAG pipeline.

    Flow:
        START → classify → greeting? → handle_greeting → END
                                   → retrieve → generate → END
    """
    graph = StateGraph(RAGState)

    # Nodes
    graph.add_node("classify", classify_query)
    graph.add_node("handle_greeting", handle_greeting)
    graph.add_node("retrieve", retrieve_documents)
    graph.add_node("generate", generate_response)

    # Edges
    graph.set_entry_point("classify")
    graph.add_conditional_edges("classify", _route_by_intent, {
        "handle_greeting": "handle_greeting",
        "retrieve": "retrieve",
    })
    graph.add_edge("handle_greeting", END)
    graph.add_edge("retrieve", "generate")
    graph.add_edge("generate", END)

    return graph.compile()