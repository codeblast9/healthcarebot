import logging
from langchain_community.chat_message_histories import SQLChatMessageHistory
from langchain_core.chat_history import BaseChatMessageHistory
from app.config import settings

logger = logging.getLogger(__name__)


def get_session_history(session_id: str) -> BaseChatMessageHistory:
    """
    Returns SQLite-backed chat history for a session.

    Why SQLite instead of Redis:
      - No extra service to run
      - Same DB already used for ingestion logs
      - SQLChatMessageHistory creates and manages its own
        'message_store' table automatically
      - To switch to MySQL in production: just change DATABASE_URL
        in .env — this file needs zero changes

    LangChain's RunnableWithMessageHistory calls this function
    on every /ask request, passing the session_id from the request.
    """
    logger.info(f"Loading session: {session_id}")
    return SQLChatMessageHistory(
        session_id=session_id,
        connection_string=settings.DATABASE_URL,
        table_name="chat_messages",
    )