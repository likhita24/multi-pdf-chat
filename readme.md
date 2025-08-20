# MultiPDF Chat App

## Introduction

---

The **MultiPDF Chat App** is a Python application that allows you to chat with multiple PDF documents. You can ask questions using natural language, and the app provides relevant answers based on the PDF content. The app uses a language model to generate accurate responses and only answers questions related to the loaded PDFs.

## How It Works

---

1. **PDF Loading:** Extracts text from multiple PDF documents.
2. **Text Chunking:** Splits text into smaller chunks for efficient processing.
3. **Language Model:** Generates embeddings of text chunks using a language model.
4. **Similarity Matching:** Compares user queries with text chunks to find the most relevant content.
5. **Response Generation:** Uses the language model to generate answers based on the selected chunks.

## Dependencies and Installation

---

1. Clone the repository:

   ```bash
   git clone <repo-url>
   ```
2. Install required dependencies:

   ```bash
   pip install -r requirements.txt
   ```
3. Add your OpenAI API key to the `.env` file.

## Usage

---

Run the app using Streamlit:

```bash
streamlit run app.py
```

---
