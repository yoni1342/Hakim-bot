"""
Memory management for the medical bot using mem0.
Stores conversation history per user for context-aware responses.
"""

from mem0 import Memory
import logging
import os
from collections import defaultdict
from datetime import datetime

logger = logging.getLogger(__name__)

# Initialize mem0 with Ollama embeddings
config = {
    "llm": {
        "provider": "ollama",
        "config": {
            "model": "qwen3:1.7b",
            "ollama_base_url": os.getenv("OLLAMA_HOST", "http://ollama:11434")
        }
    },
    "embedder": {
        "provider": "ollama",
        "config": {
            "model": "nomic-embed-text:latest",
            "ollama_base_url": os.getenv("OLLAMA_HOST", "http://ollama:11434")
        }
    },
    "vector_store": {
        "provider": "qdrant",
        "config": {
            "collection_name": "medical_bot_memory",
            "host": os.getenv("QDRANT_HOST", "qdrant"),
            "port": int(os.getenv("QDRANT_PORT", "6333")),
            "embedding_model_dims": 768,
        }
    },
}

# Initialize memory
memory = Memory.from_config(config)

# In-memory conversation history (simple approach for immediate context)
# Format: {user_id: [(role, message, timestamp), ...]}
conversation_history = defaultdict(list)
MAX_HISTORY_PER_USER = 10

def add_to_memory(user_id: str, message: str, role: str = "user"):
    """
    Add a message to user's conversation memory.

    Args:
        user_id: Telegram user ID
        message: The message content
        role: Either 'user' or 'assistant'
    """
    try:
        # Add to in-memory conversation history for immediate context
        conversation_history[user_id].append((role, message, datetime.now()))

        # Keep only last N messages
        if len(conversation_history[user_id]) > MAX_HISTORY_PER_USER:
            conversation_history[user_id] = conversation_history[user_id][-MAX_HISTORY_PER_USER:]

        # Also add to mem0 for long-term memory (runs in background)
        memory.add(
            messages=[{"role": role, "content": message}],
            user_id=user_id
        )
        logger.info(f"Added {role} message to memory for user {user_id}")
    except Exception as e:
        logger.error(f"Error adding to memory: {e}")

def get_relevant_context(user_id: str, query: str, limit: int = 5) -> str:
    """
    Retrieve relevant conversation context for the user.

    Args:
        user_id: Telegram user ID
        query: Current user query (not used in current implementation)
        limit: Number of recent messages to retrieve

    Returns:
        Formatted context string with recent conversation history
    """
    try:
        # Get recent conversation history from in-memory store
        if user_id not in conversation_history or len(conversation_history[user_id]) == 0:
            return ""

        # Get last N messages (limit * 2 to account for user + assistant pairs)
        recent_messages = conversation_history[user_id][-(limit * 2):]

        # Format as conversation
        context_parts = []
        for role, message, timestamp in recent_messages:
            if role == "user":
                context_parts.append(f"User: {message}")
            else:
                context_parts.append(f"Assistant: {message}")

        context = "\n".join(context_parts)
        logger.info(f"Retrieved {len(recent_messages)} conversation messages for user {user_id}")
        return context

    except Exception as e:
        logger.error(f"Error retrieving conversation history: {e}")
        return ""

def get_all_memories(user_id: str) -> list:
    """
    Get all memories for a specific user.

    Args:
        user_id: Telegram user ID

    Returns:
        List of all memories
    """
    try:
        memories = memory.get_all(user_id=user_id)
        return memories
    except Exception as e:
        logger.error(f"Error getting all memories: {e}")
        return []

def clear_user_memory(user_id: str):
    """
    Clear all memories for a specific user.

    Args:
        user_id: Telegram user ID
    """
    try:
        # Clear in-memory conversation history
        if user_id in conversation_history:
            conversation_history[user_id] = []
            logger.info(f"Cleared in-memory conversation history for user {user_id}")

        # Clear mem0 long-term memory
        memories = memory.get_all(user_id=user_id)
        for mem in memories:
            memory.delete(memory_id=mem["id"])
        logger.info(f"Cleared mem0 memory for user {user_id}")
    except Exception as e:
        logger.error(f"Error clearing memory: {e}")
