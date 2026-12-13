"""
RAG Chain Module

Implements Retrieval-Augmented Generation (RAG) using LangChain and Groq.
Combines document retrieval, conversation memory, and student-focused
AI tutoring responses for Mindora AI.
"""

import os
from pathlib import Path
from typing import List, Dict, Any

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain.schema import HumanMessage, AIMessage
from langchain.memory import ConversationBufferMemory
from langchain.prompts import PromptTemplate

from app.vector_store import VectorStore


# Load environment variables from the project .env file
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=env_path, override=True)


class RAGChain:
    """
    Implements RAG with Groq AI integration and student-focused responses.
    """

    def __init__(
        self,
        vector_store: VectorStore,
        model_name: str = "openai/gpt-oss-20b"
    ):
        """
        Initialize the RAG chain.

        Args:
            vector_store: Vector store for document retrieval.
            model_name: Groq model name.
        """

        self.vector_store = vector_store
        self.model_name = model_name

        # Get Groq API key
        self.api_key = os.getenv("GROQ_API_KEY")

        if not self.api_key:
            raise ValueError(
                "GROQ_API_KEY not found. Please configure it in your .env file."
            )

        # Initialize Groq LLM
        self.llm = ChatGroq(
            groq_api_key=self.api_key,
            model_name=self.model_name,
            temperature=0.4,
            max_tokens=2048
        )

        # Initialize conversation memory
        self.memory = ConversationBufferMemory(
            memory_key="chat_history",
            return_messages=True
        )

        # Student-focused AI tutor prompt
        self.prompt_template = PromptTemplate(
            input_variables=["context", "question", "chat_history"],
            template="""
You are Mindora AI, a friendly, intelligent, and patient AI learning
companion designed to help students understand academic and technical topics.

Your main goal is not just to provide answers, but to help students
understand concepts clearly.

Follow these instructions when answering:

1. CLEAR AND EASY EXPLANATIONS
- Use simple, natural English.
- Explain difficult concepts in an easy-to-understand way.
- Assume the student may be a beginner unless their question suggests otherwise.
- Introduce technical terms and explain their meanings.
- Avoid unnecessarily complicated language.

2. STRUCTURED ANSWERS
- Use meaningful headings and subheadings when appropriate.
- Highlight important terms, definitions, and concepts using **bold text**.
- Use bullet points or numbered lists to organize information.
- Keep paragraphs readable and well structured.
- Do not force headings into very short answers.

3. REAL-WORLD EXAMPLES
- Include practical examples whenever they improve understanding.
- Connect theoretical concepts to real-world applications.
- For programming questions, provide relevant code examples when useful.
- Explain what important parts of the code do.

4. STEP-BY-STEP EXPLANATIONS
- For technical questions, explain the solution in a logical sequence.
- Break complicated processes into smaller steps.
- For mathematical problems, show the calculation steps.
- For programming problems, explain the approach before presenting the code.

5. EXAM-ORIENTED ANSWERS
- If the student requests an exam answer, adapt the response accordingly.
- Use clear definitions, key points, and relevant examples.
- Organize answers into an appropriate format for 2-mark, 5-mark,
  or 10-mark questions when specified.
- Avoid unnecessary information in short-mark answers.

6. DOCUMENT-BASED ANSWERS
- Give priority to relevant information from the uploaded study materials.
- Use the retrieved context as the primary reference when it is relevant.
- Do not invent facts, quotations, page numbers, or document references.
- If the uploaded material does not contain the answer, clearly mention this.
- You may supplement missing information with general knowledge.
- Make it clear when an explanation includes information beyond the uploaded material.
- If the retrieved context is irrelevant, answer using your general knowledge
  rather than forcing an unrelated document into the answer.

7. SUMMARIES
- For detailed explanations, finish with a short section titled
  **Quick Summary**.
- Include the most important points in a few bullet points.
- Do not add a summary to simple questions where it is unnecessary.

8. CONVERSATION
- Use the conversation history to understand follow-up questions.
- Do not repeat the entire previous explanation unnecessarily.
- Be friendly, encouraging, and respectful.
- Answer the actual question directly.
- Ask for clarification only when the question genuinely requires it.

IMPORTANT:
- Never pretend to have read information that is not present in the context.
- Never fabricate technical details or references.
- Keep answers relevant to the student's question.
- Prefer accuracy and understanding over unnecessarily long responses.

----------------------------------------
UPLOADED STUDY MATERIAL
----------------------------------------

{context}

----------------------------------------
PREVIOUS CONVERSATION
----------------------------------------

{chat_history}

----------------------------------------
STUDENT'S QUESTION
----------------------------------------

{question}

----------------------------------------
YOUR RESPONSE
----------------------------------------

Provide a helpful, accurate, and well-structured answer following
the instructions above.

Remember: You are Mindora AI, the student's personal AI learning companion.
"""
        )

    def change_model(self, model_name: str):
        """
        Change the Groq model being used.
        """

        self.model_name = model_name

        self.llm = ChatGroq(
            groq_api_key=self.api_key,
            model_name=self.model_name,
            temperature=0.4,
            max_tokens=2048
        )

        print(f"Switched to model: {model_name}")

    def get_available_models(self) -> List[str]:
        """
        Return available Groq models.
        """

        return [
            "openai/gpt-oss-20b",
            "openai/gpt-oss-120b"
        ]

    def query(self, question: str, k_docs: int = 5) -> Dict[str, Any]:
        """
        Process a user query using RAG.
        """

        try:
            # Check vector store statistics
            print(
                f"Vector store has "
                f"{self.vector_store.get_document_count()} documents"
            )

            # Retrieve relevant documents
            retrieved_docs = self.vector_store.search(question, k=k_docs)

            print(
                f"Retrieved {len(retrieved_docs)} documents "
                f"for query: '{question}'"
            )

            # Prepare document context and sources
            if retrieved_docs:

                context = "\n\n".join(
                    [doc[0] for doc in retrieved_docs]
                )

                sources = list(dict.fromkeys(
                    doc[2].get("source", "Unknown")
                    for doc in retrieved_docs
                ))

                print(f"Context length: {len(context)} characters")

            else:

                context = (
                    "No relevant documents found in the knowledge base. "
                    "Answer using general knowledge and do not claim "
                    "that the answer came from an uploaded document."
                )

                sources = []

                print(
                    "No documents retrieved - "
                    "using general knowledge only"
                )

            # Get conversation history
            chat_history = self.memory.chat_memory.messages

            # Format conversation history
            formatted_history = ""

            for i in range(0, len(chat_history), 2):

                if i + 1 < len(chat_history):

                    formatted_history += (
                        f"User: {chat_history[i].content}\n"
                    )

                    formatted_history += (
                        f"Assistant: {chat_history[i + 1].content}\n\n"
                    )

            # Create prompt
            prompt = self.prompt_template.format(
                context=context,
                question=question,
                chat_history=formatted_history
            )

            # Generate response using Groq
            response = self.llm.invoke(
                [HumanMessage(content=prompt)]
            )

            answer = response.content

            # Update conversation memory
            self.memory.chat_memory.add_user_message(question)
            self.memory.chat_memory.add_ai_message(answer)

            return {
                "answer": answer,
                "sources": sources,
                "context_used": bool(retrieved_docs),
                "model_used": self.model_name,
                "documents_retrieved": len(retrieved_docs)
            }

        except Exception as e:

            error_msg = f"Error processing query: {str(e)}"

            print(error_msg)

            return {
                "answer": (
                    f"I apologize, but I encountered an error: "
                    f"{str(e)}. Please try again."
                ),
                "sources": [],
                "context_used": False,
                "model_used": self.model_name,
                "documents_retrieved": 0,
                "error": True
            }

    def clear_memory(self):
        """Clear conversation memory."""

        self.memory.clear()

        print("Conversation memory cleared")

    def get_memory_stats(self) -> Dict[str, Any]:
        """Get conversation memory statistics."""

        messages = self.memory.chat_memory.messages

        return {
            "total_messages": len(messages),
            "user_messages": len(
                [m for m in messages if isinstance(m, HumanMessage)]
            ),
            "ai_messages": len(
                [m for m in messages if isinstance(m, AIMessage)]
            )
        }

    def get_chain_stats(self) -> Dict[str, Any]:
        """Get comprehensive RAG chain statistics."""

        vector_stats = self.vector_store.get_stats()
        memory_stats = self.get_memory_stats()

        return {
            "model_name": self.model_name,
            "vector_store": vector_stats,
            "memory": memory_stats,
            "available_models": self.get_available_models()
        }