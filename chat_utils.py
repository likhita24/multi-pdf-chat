from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

def get_conversation_chain(vectorstore):
    """
    Create conversational chain bound ONLY to provided vectorstore.

    The chain returns answers based ONLY on the selected docs.
    """
    llm = ChatOpenAI(
        temperature=0.2,
        model_name="gpt-3.5-turbo"
    )

    retriever = vectorstore.as_retriever(
        search_type="similarity",
        search_kwargs={"k": 4}
    )

    template = """You are a helpful assistant that answers questions based on the provided context.
If you don't know the answer from this context, say you don't know — do not guess.

Context:
{context}

Question: {question}

Answer:"""

    prompt = ChatPromptTemplate.from_template(template)

    def format_docs(docs):
        return "\n\n".join(doc.page_content for doc in docs)

    chain = (
        {
            "context": retriever | format_docs,
            "question": RunnablePassthrough()
        }
        | prompt
        | llm
        | StrOutputParser()
    )

    class ConversationWrapper:
        """
        Wrapper so app.py can call .chain.invoke()
        and maintain internal simple chat memory.
        """
        def __init__(self, chain):
            self.chain = chain
            self.chat_history = []

        def __call__(self, inputs):
            question = inputs.get("question", "")
            answer = self.chain.invoke(question)
            self.chat_history.append((question, answer))
            return {"answer": answer}

    return ConversationWrapper(chain)
