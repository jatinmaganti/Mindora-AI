# Mindora AI
### Your Personal AI Learning Companion

An AI-powered learning assistant that helps students understand their study materials through intelligent document processing and Retrieval-Augmented Generation (RAG).

Mindora AI allows students to upload their academic documents and ask questions, receive simplified explanations, explore concepts, and learn interactively using AI.

---

## Overview

Mindora AI is a full-stack AI learning application built using Flask, LangChain, Groq LLMs, Sentence-BERT, and FAISS.

It uses Retrieval-Augmented Generation (RAG) to retrieve relevant information from uploaded documents and generate context-aware answers.

Instead of simply generating generic responses, Mindora AI uses the student's uploaded study materials as its knowledge source to provide more relevant explanations.

---

## Features

### AI-Powered Learning
- Context-aware question answering using RAG.
- Simple and beginner-friendly explanations.
- Structured responses with headings, bullet points, and summaries.
- Step-by-step explanations for technical concepts and programming questions.
- Real-world examples to improve understanding.

### Document Intelligence
- Upload and process multiple document formats.
- Extract text and divide documents into smaller chunks.
- Generate semantic embeddings using Sentence-BERT.
- Store and retrieve document embeddings using FAISS.
- Retrieve relevant context to answer student questions.

### Supported File Formats

| Format | Extension |
|---|---|
| PDF | `.pdf` |
| Word | `.docx` |
| PowerPoint | `.pptx` |
| Excel | `.xlsx` |
| CSV | `.csv` |
| Text | `.txt` |
| Markdown | `.md` |

### Chat & User Interface
- Interactive AI chat interface.
- Conversation memory for contextual discussions.
- Multiple Groq model selection.
- Responsive web interface.
- Custom Midnight Neon theme.
- Personalized Mindora AI branding.

---

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Backend | Flask |
| Frontend | HTML, CSS, JavaScript |
| LLM Integration | Groq API |
| AI Framework | LangChain |
| Embedding Model | Sentence-BERT |
| Vector Database | FAISS |
| Document Processing | PyMuPDF, python-docx, python-pptx, Pandas, OpenPyXL |
| Environment Management | Python Virtual Environment |

---

## How It Works

Mindora AI follows a Retrieval-Augmented Generation architecture.

1. **Document Upload:** Students upload their study materials.
2. **Text Extraction:** The document processor extracts text from the uploaded files.
3. **Text Chunking:** Extracted content is divided into smaller chunks.
4. **Embedding Generation:** Sentence-BERT converts text chunks into numerical embeddings.
5. **Vector Storage:** FAISS stores the embeddings for efficient similarity searches.
6. **Question Processing:** The student asks a question through the chat interface.
7. **Context Retrieval:** FAISS retrieves relevant document chunks.
8. **AI Response Generation:** LangChain sends the retrieved context and question to the selected Groq model.
9. **Personalized Learning:** Mindora AI generates a structured, context-aware explanation.

---

## Application Screenshots

Add screenshots of your running application here.

Suggested screenshots:
- Mindora AI homepage
- Document upload interface
- AI-generated answer
- Code explanation
- Chat interface

---

## Project Structure

```text
AI_tutor/
│
├── app.py
├── requirements.txt
├── README.md
├── .env
│
├── app/
│   ├── __init__.py
│   ├── routes.py
│   ├── rag_chain.py
│   ├── document_processor.py
│   └── vector_store.py
│
├── templates/
│   └── index.html
│
├── static/
│   ├── css/
│   │   └── style.css
│   ├── js/
│   │   └── app.js
│   └── images/
│
├── data/
├── uploads/
│
├── vector_store.index
└── vector_store_metadata.json
```

---

## Installation & Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

Navigate into the project directory:

```bash
cd AI_tutor
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\Activate.ps1
```

For macOS/Linux:

```bash
source venv/bin/activate
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root directory.

Add your Groq API key:

```env
GROQ_API_KEY=your_groq_api_key_here
```

**Important:** Never upload your `.env` file or expose your API key publicly.

### 5. Run the Application

```bash
python app.py
```

Open your browser and visit:

```text
http://127.0.0.1:5000
```

---

## Future Enhancements

- Document source attribution with page references.
- Improved syntax highlighting and code interaction.
- Chat history and multiple conversation management.
- AI-generated study notes and summaries.
- Flashcard generation.
- AI-generated practice tests and MCQs.
- Downloadable study materials.

---

## Project Motivation

Students often spend considerable time searching through lengthy PDFs, presentations, and notes to understand specific topics.

Mindora AI aims to simplify this process by bringing document understanding and conversational AI into one platform.

The goal is to make studying more interactive, accessible, and efficient.

---

**Mindora AI — Learn smarter, understand better.**