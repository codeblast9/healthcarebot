"""
rag_chain.py — LangChain chain assembly

Responsibility: Wire the retriever, LLM, and prompts into a
conversational RAG chain.

Two-step chain:
  Step 1 — Contextualize:
    Takes chat history + new question → rewrites question to be standalone
    Example:
      History: "What is metformin?"  →  "It's a diabetes drug."
      New Q:   "What are its side effects?"
      Rewritten: "What are the side effects of metformin?"

  Step 2 — Answer:
    Takes standalone question → retrieves chunks → generates answer
    Gemini ONLY uses retrieved context, never outside knowledge.
"""

import logging
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.chains import create_history_aware_retriever, create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain

from app.llm import get_llm
from app.pipeline.retriever import get_retriever

logger = logging.getLogger(__name__)

_rag_chain = None


def get_rag_chain():
    """
    Returns the singleton RAG chain.
    Rebuilds if called after a new document is ingested
    (retriever needs to point to updated index).
    """
    global _rag_chain
    if _rag_chain is not None:
        return _rag_chain

    logger.info("Building RAG chain...")
    llm = get_llm()

    # Step 1 prompt — rewrite question using history
    contextualize_prompt = ChatPromptTemplate.from_messages([
        ("system",
         "Given chat history and the latest user question, "
         "reformulate it as a standalone question. "
         "Do NOT answer — only reformulate if needed."),
        MessagesPlaceholder("chat_history"),
        ("human", "{input}"),
    ])

    history_aware_retriever = create_history_aware_retriever(
        llm=llm,
        retriever=get_retriever(),
        prompt=contextualize_prompt,
    )

    # Step 2 prompt — answer from context only
    qa_prompt = ChatPromptTemplate.from_messages([
        ("system",
         """You are a professional healthcare information assistant.

RULES:

Answer ONLY using information found in the provided context.
Do NOT use outside knowledge, assumptions, or information not present in the retrieved context.
You may summarize, combine, and infer relationships between facts that are explicitly present in the context.
If the answer is not stated directly but can be reasonably inferred from the context, provide the inferred answer and clearly indicate that it is based on information found in the document.
If the context contains partial information related to the question, provide the available information and explain any limitations.
Only respond with:
"I could not find this information in the provided documents."
when the retrieved context contains no information relevant to the user's question.
Never guess, fabricate, or invent medical facts.
Do not provide diagnoses, treatment plans, prescriptions, or medical advice beyond what is stated in the context.
Be clear, professional, concise, and cite information from the context when possible.

RESPONSE PRIORITY:

1. Direct answer from context
2. Reasonable inference from context
3. Partial answer from context
4. "I could not find this information in the provided documents."

Context:
{context}"""),
        MessagesPlaceholder("chat_history"),
        ("human", "{input}"),
    ])

    qa_chain = create_stuff_documents_chain(llm=llm, prompt=qa_prompt)

    _rag_chain = create_retrieval_chain(history_aware_retriever, qa_chain)
    logger.info("✓ RAG chain ready.")
    return _rag_chain


def reset_rag_chain() -> None:
    """
    Called after every ingest so the next /ask
    rebuilds the chain with the updated FAISS index.
    """
    global _rag_chain
    _rag_chain = None
    logger.info("RAG chain reset — will rebuild on next /ask.")