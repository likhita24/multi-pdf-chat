# MultiPDF Chat App — With Document Management

This is a Streamlit application that enables chatting with PDF documents using OpenAI embeddings + vector search.

You can upload multiple PDFs, select which ones to include in context, process them into embeddings, and then ask questions — the model will answer based only on selected PDFs.

---

## Core Task — Document Management (Assignment Requirement)

Originally the app treated *all uploaded PDFs* as one group and always used everything.

This implementation adds full user control:

| Requirement from task | Status |
|-----------------------|--------|
| Maintain list of uploaded PDFs in session | ✅ implemented |
| Allow user to select which documents are active | ✅ checkbox per document |
| Remove / delete individual PDFs | ✅ delete button next to each file |
| Vectorstore uses only selected docs | ✅ processing triggered manually |
| Chat answers only use processed selected docs | ✅ conversation bound to processed selection |

### Behaviour Summary

- Upload PDFs → they appear in “Your Documents”
- You can select / unselect documents individually
- You must press **Process Selected Documents** to rebuild the embeddings
- If you change selection or delete a file → app warns you that reprocessing is needed
- Deleting a file removes it from all state and it will not be used anymore

> This makes document context explicit, controlled, and consistent.

---

## How It Works (High Level)

- Extract text from PDF files
- Split into chunks
- Create embeddings
- Store in VectorStore (FAISS)
- LLM answers questions using similarity search

---

## Installation & Setup

```bash
git clone <repo-url>
cd <repo-folder>

python -m venv venv   
source venv/bin/activate  # Mac/Linux
venv\Scripts\activate  # Windows

pip install -r requirements.txt

streamlit run app.py
```