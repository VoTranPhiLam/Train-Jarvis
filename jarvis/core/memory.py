"""
Memory System - Long-term knowledge and context management.
Uses vector database for semantic search and traditional DB for structured data.
"""

import json
from datetime import datetime
from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path
import hashlib

import chromadb
from chromadb.config import Settings as ChromaSettings

from jarvis.models.schemas import Message, Trade, Decision
from jarvis.core.config import settings


class MemorySystem:
    """
    Manages Jarvis's long-term memory and knowledge base.
    Combines vector storage for semantic search with structured data storage.
    """

    def __init__(self, persist_directory: Optional[Path] = None):
        """
        Initialize memory system.

        Args:
            persist_directory: Directory for persisting vector database
        """
        self.persist_directory = persist_directory or settings.vector_db_path
        self.persist_directory.mkdir(parents=True, exist_ok=True)

        # Initialize ChromaDB
        self.chroma_client = chromadb.Client(ChromaSettings(
            persist_directory=str(self.persist_directory),
            anonymized_telemetry=False
        ))

        # Create collections
        self.conversations_collection = self._get_or_create_collection("conversations")
        self.trades_collection = self._get_or_create_collection("trades")
        self.decisions_collection = self._get_or_create_collection("decisions")
        self.knowledge_collection = self._get_or_create_collection("knowledge")

    def _get_or_create_collection(self, name: str):
        """Get or create a ChromaDB collection."""
        try:
            return self.chroma_client.get_collection(name)
        except Exception:
            return self.chroma_client.create_collection(
                name=name,
                metadata={"hnsw:space": "cosine"}
            )

    def _generate_id(self, content: str, prefix: str = "") -> str:
        """Generate unique ID from content."""
        timestamp = datetime.utcnow().isoformat()
        hash_input = f"{prefix}{content}{timestamp}"
        return hashlib.md5(hash_input.encode()).hexdigest()

    async def store_conversation(
        self,
        messages: List[Message],
        embedding_fn,
        metadata: Optional[Dict[str, Any]] = None
    ):
        """
        Store conversation in memory.

        Args:
            messages: List of conversation messages
            embedding_fn: Function to generate embeddings
            metadata: Additional metadata
        """
        conversation_text = "\n".join([
            f"{msg.role.value}: {msg.content}" for msg in messages
        ])

        embedding = await embedding_fn(conversation_text)

        doc_id = self._generate_id(conversation_text, "conv_")
        meta = {
            "timestamp": datetime.utcnow().isoformat(),
            "message_count": len(messages),
            **(metadata or {})
        }

        self.conversations_collection.add(
            ids=[doc_id],
            embeddings=[embedding],
            documents=[conversation_text],
            metadatas=[meta]
        )

    async def store_trade(
        self,
        trade: Trade,
        embedding_fn,
        metadata: Optional[Dict[str, Any]] = None
    ):
        """
        Store trade information in memory.

        Args:
            trade: Trade object
            embedding_fn: Function to generate embeddings
            metadata: Additional metadata
        """
        trade_text = (
            f"Trade: {trade.action.value} {trade.volume} {trade.symbol} "
            f"at {trade.price}, status: {trade.status.value}, "
            f"profit: {trade.profit}"
        )

        embedding = await embedding_fn(trade_text)

        doc_id = self._generate_id(trade_text, "trade_")
        meta = {
            "timestamp": datetime.utcnow().isoformat(),
            "symbol": trade.symbol,
            "action": trade.action.value,
            "status": trade.status.value,
            "profit": trade.profit or 0.0,
            **(metadata or {})
        }

        self.trades_collection.add(
            ids=[doc_id],
            embeddings=[embedding],
            documents=[trade_text],
            metadatas=[meta]
        )

    async def store_decision(
        self,
        decision: Decision,
        embedding_fn,
        metadata: Optional[Dict[str, Any]] = None
    ):
        """
        Store AI decision in memory.

        Args:
            decision: Decision object
            embedding_fn: Function to generate embeddings
            metadata: Additional metadata
        """
        decision_text = (
            f"Decision: {decision.decision_type.value} - {decision.description}\n"
            f"Reasoning: {decision.reasoning}\n"
            f"Confidence: {decision.confidence.value}\n"
            f"Actions: {', '.join(decision.recommended_actions)}"
        )

        embedding = await embedding_fn(decision_text)

        doc_id = self._generate_id(decision_text, "decision_")
        meta = {
            "timestamp": datetime.utcnow().isoformat(),
            "decision_type": decision.decision_type.value,
            "confidence": decision.confidence.value,
            "risk_level": decision.risk_level,
            **(metadata or {})
        }

        self.decisions_collection.add(
            ids=[doc_id],
            embeddings=[embedding],
            documents=[decision_text],
            metadatas=[meta]
        )

    async def store_knowledge(
        self,
        knowledge_text: str,
        embedding_fn,
        category: str = "general",
        metadata: Optional[Dict[str, Any]] = None
    ):
        """
        Store general knowledge in memory.

        Args:
            knowledge_text: Knowledge content
            embedding_fn: Function to generate embeddings
            category: Knowledge category
            metadata: Additional metadata
        """
        embedding = await embedding_fn(knowledge_text)

        doc_id = self._generate_id(knowledge_text, f"knowledge_{category}_")
        meta = {
            "timestamp": datetime.utcnow().isoformat(),
            "category": category,
            **(metadata or {})
        }

        self.knowledge_collection.add(
            ids=[doc_id],
            embeddings=[embedding],
            documents=[knowledge_text],
            metadatas=[meta]
        )

    async def search_similar(
        self,
        query: str,
        embedding_fn,
        collection_name: str = "knowledge",
        n_results: int = 5,
        filter_metadata: Optional[Dict[str, Any]] = None
    ) -> List[Tuple[str, float, Dict[str, Any]]]:
        """
        Search for similar items in memory.

        Args:
            query: Search query
            embedding_fn: Function to generate query embedding
            collection_name: Collection to search in
            n_results: Number of results to return
            filter_metadata: Metadata filters

        Returns:
            List of (document, distance, metadata) tuples
        """
        collection_map = {
            "conversations": self.conversations_collection,
            "trades": self.trades_collection,
            "decisions": self.decisions_collection,
            "knowledge": self.knowledge_collection
        }

        collection = collection_map.get(collection_name)
        if not collection:
            raise ValueError(f"Unknown collection: {collection_name}")

        query_embedding = await embedding_fn(query)

        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            where=filter_metadata
        )

        # Combine results
        output = []
        if results['documents'] and results['documents'][0]:
            for doc, distance, meta in zip(
                results['documents'][0],
                results['distances'][0],
                results['metadatas'][0]
            ):
                output.append((doc, distance, meta))

        return output

    async def get_relevant_context(
        self,
        query: str,
        embedding_fn,
        max_results: int = 5
    ) -> str:
        """
        Get relevant context from all collections for a query.

        Args:
            query: Search query
            embedding_fn: Function to generate embeddings
            max_results: Maximum results per collection

        Returns:
            Formatted context string
        """
        context_parts = []

        # Search each collection
        for collection_name in ["knowledge", "decisions", "trades", "conversations"]:
            results = await self.search_similar(
                query=query,
                embedding_fn=embedding_fn,
                collection_name=collection_name,
                n_results=max_results
            )

            if results:
                context_parts.append(f"\n=== {collection_name.upper()} ===")
                for doc, distance, meta in results:
                    context_parts.append(f"[Relevance: {1-distance:.2f}] {doc[:200]}...")

        return "\n".join(context_parts) if context_parts else "No relevant context found."

    def clear_collection(self, collection_name: str):
        """Clear a specific collection."""
        self.chroma_client.delete_collection(collection_name)
        self._get_or_create_collection(collection_name)

    def get_statistics(self) -> Dict[str, int]:
        """Get memory statistics."""
        return {
            "conversations": self.conversations_collection.count(),
            "trades": self.trades_collection.count(),
            "decisions": self.decisions_collection.count(),
            "knowledge": self.knowledge_collection.count()
        }


class ContextManager:
    """
    Manages conversation context and memory retrieval.
    Ensures relevant information is included in prompts.
    """

    def __init__(self, memory_system: MemorySystem, ai_engine):
        """
        Initialize context manager.

        Args:
            memory_system: MemorySystem instance
            ai_engine: AIEngine instance for embeddings
        """
        self.memory = memory_system
        self.ai_engine = ai_engine

    async def build_context(
        self,
        query: str,
        include_history: bool = True,
        max_context_items: int = 5
    ) -> str:
        """
        Build context for AI prompt.

        Args:
            query: User query
            include_history: Include conversation history
            max_context_items: Maximum context items to retrieve

        Returns:
            Formatted context string
        """
        context_parts = ["=== RELEVANT CONTEXT ==="]

        # Get relevant memory
        relevant_context = await self.memory.get_relevant_context(
            query=query,
            embedding_fn=self.ai_engine.get_embedding,
            max_results=max_context_items
        )

        if relevant_context:
            context_parts.append(relevant_context)

        # Add conversation history if enabled
        if include_history:
            history = self.ai_engine.get_history()
            if history:
                context_parts.append("\n=== RECENT CONVERSATION ===")
                for msg in history[-5:]:  # Last 5 messages
                    context_parts.append(f"{msg.role.value}: {msg.content[:150]}...")

        return "\n".join(context_parts)
