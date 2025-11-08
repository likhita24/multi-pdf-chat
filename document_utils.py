from PyPDF2 import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS

def extract_text_from_pdfs(pdf_docs):
    """
    Extract text ONLY from SELECTED PDF file-like objects.
    Returns combined text string.
    """
    if not pdf_docs:
        raise ValueError("No PDF documents provided")

    collected_texts = []

    for pdf in pdf_docs:
        pdf.seek(0)
        reader = PdfReader(pdf)

        text_parts = []
        for page_num, page in enumerate(reader.pages):
            try:
                content = page.extract_text()
                if content and content.strip():
                    text_parts.append(content)
            except Exception:
                continue

        if text_parts:
            collected_texts.append("\n".join(text_parts))

    if not collected_texts:
        raise ValueError("No text content extracted")

    return "\n\n--- DOCUMENT SEPARATOR ---\n\n".join(collected_texts)


def build_vectorstore(text):
    """
    Build FAISS vectorstore from text of selected docs.
    Creates embeddings & returns vectorstore instance.
    """
    if not text or not text.strip():
        raise ValueError("No text content to process.")

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        length_function=len,
        separators=["\n\n", "\n", " ", ""]
    )

    chunks = text_splitter.split_text(text)
    embeddings = OpenAIEmbeddings()
    vectorstore = FAISS.from_texts(texts=chunks, embedding=embeddings)
    return vectorstore
