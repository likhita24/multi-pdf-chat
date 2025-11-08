import io
import streamlit as st
from dotenv import load_dotenv

from document_utils import extract_text_from_pdfs, build_vectorstore
from chat_utils import get_conversation_chain
from htmlTemplates import css, render_message


load_dotenv()
st.set_page_config(page_title="Chat with Multiple PDFs", page_icon="📚", layout="wide")
st.write(css, unsafe_allow_html=True)


# =========================================================
# SESSION STATE INIT — we maintain 3 separate doc states
# uploaded_docs  -> all PDFs user ever uploaded in session
# selected_docs  -> user toggled these for context
# processed_docs -> actually embedded docs (vectorstore)
# =========================================================
if "uploaded_docs" not in st.session_state:
    st.session_state.uploaded_docs = {}

if "selected_docs" not in st.session_state:
    st.session_state.selected_docs = []

if "processed_docs" not in st.session_state:
    st.session_state.processed_docs = []

if "conversation" not in st.session_state:
    st.session_state.conversation = None

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "uploaded_files_cache" not in st.session_state:
    st.session_state.uploaded_files_cache = set()



# =========================================================
# UTIL HANDLERS
# =========================================================
def handle_file_deletion(name: str):
    """
    Remove a file from all session states completely.
    """
    # remove from uploaded
    st.session_state.uploaded_docs.pop(name, None)
    # remove from selection lists
    st.session_state.selected_docs = [d for d in st.session_state.selected_docs if d != name]
    st.session_state.processed_docs = [d for d in st.session_state.processed_docs if d != name]
    # reset conversation (because context changes)
    st.session_state.conversation = None
    # delete the checkbox widget so the UI row disappears
    st.session_state.pop(f"chk_{name}", None)
    st.session_state.skip_uploader_once = True
    st.toast(f"🗑️ Deleted {name}", icon="🗑️")
    st.rerun()


def handle_checkbox_change(name: str):
    """
    Fired when a document checkbox is toggled.
    If unselected → remove from selected list & invalidate conversation.
    If selected again → just mark selected BUT do not auto-process.
    """
    if name in st.session_state.selected_docs:
        st.session_state.selected_docs.remove(name)
        if name in st.session_state.processed_docs:
            st.session_state.processed_docs.remove(name)
        st.session_state.conversation = None
    else:
        st.session_state.selected_docs.append(name)
        st.session_state.conversation = None


def process_documents():
    """
    Called when user presses "Process Selected Documents".

    Steps:
    - take ONLY selected docs
    - extract text
    - build vectorstore
    - attach conversation chain to session
    """
    selected_files = []
    for name in st.session_state.selected_docs:
        if name in st.session_state.uploaded_docs:
            selected_files.append(io.BytesIO(st.session_state.uploaded_docs[name]))

    if not selected_files:
        st.error("❌ No valid files to process")
        return

    text_data = extract_text_from_pdfs(selected_files)
    if not text_data.strip():
        st.error("❌ No text in PDFs")
        return

    with st.spinner("🧠 Building VectorStore..."):
        vectorstore = build_vectorstore(text_data)

    st.session_state.processed_docs = list(st.session_state.selected_docs)
    st.session_state.conversation = get_conversation_chain(vectorstore)
    st.success("✅ Ready to chat!")


# =========================================================
# SIDEBAR — DOCUMENT MANAGER
# =========================================================
with st.sidebar:
    st.header("📄 Document Manager")

    uploaded = st.file_uploader(
        "Upload PDFs",
        type=["pdf"],
        accept_multiple_files=True,
        label_visibility="collapsed",
        key="file_uploader"
    )

    # add new uploads → also default select them
    if uploaded:
        for f in uploaded:
            # only add files that were not handled earlier in this session
            if f.name not in st.session_state.uploaded_files_cache:
                st.session_state.uploaded_files_cache.add(f.name)
                st.session_state.uploaded_docs[f.name] = f.read()
                st.session_state.selected_docs.append(f.name)


    st.markdown("---")

    if not st.session_state.uploaded_docs:
        st.info("📂 No documents uploaded")
    else:
        st.markdown("### 📋 Your Documents")

        for name in list(st.session_state.uploaded_docs.keys()):
            col1, col2, col3 = st.columns([0.12, 0.63, 0.25])

            # select / unselect doc
            with col1:
                st.checkbox(
                    "sel",
                    value=(name in st.session_state.selected_docs),
                    key=f"chk_{name}",
                    on_change=handle_checkbox_change,
                    args=(name,),
                    label_visibility="collapsed",
                )

            # display name
            with col2:
                st.markdown(f"<span class='doc-name'>{name}</span>", unsafe_allow_html=True)

            # delete doc
            with col3:
                if st.button("🗑️", key=f"del_{name}", help="Delete", use_container_width=True):
                    handle_file_deletion(name)

        st.markdown("---")

        # active = docs actually embedded
        active = [d for d in st.session_state.selected_docs if d in st.session_state.processed_docs]
        st.markdown("### 📌 Active Documents")
        if active:
            for d in active:
                st.markdown(f"🟢 **{d}**")
        else:
            st.info("No active docs - press Process Selected")

        st.markdown("---")

        # show reprocess hint if selection changed or new docs added
        needs_reprocess = set(st.session_state.selected_docs) != set(st.session_state.processed_docs)

        # manual process button FIRST
        if st.button("🚀 Process Selected Documents", type="primary", use_container_width=True):
            process_documents()
            st.rerun()

        # show message AFTER button logic
        if st.session_state.processed_docs and needs_reprocess:
            st.caption("⚠️ Files changed — click Process Selected Documents")
            st.toast("⚠️ Files changed — click Process Selected Documents", icon="⚠️")



# =========================================================
# MAIN CHAT
# =========================================================
st.markdown("<h1 class='main-title'>📚 Chat with Your PDFs</h1>", unsafe_allow_html=True)

if not st.session_state.uploaded_docs:
    st.info("👈 Upload PDFs and click Process Selected Documents first")

else:
    # show conversation chat bubbles
    for msg in st.session_state.chat_history:
        is_user = msg["type"] in ["human","user"]
        st.markdown(render_message(msg["content"], is_user), unsafe_allow_html=True)

    # handle new questions
    if st.session_state.conversation:
        question = st.chat_input("Ask something...")
        if question:
            st.session_state.chat_history.append({"type": "human", "content": question})
            answer = st.session_state.conversation.chain.invoke(question)
            st.session_state.chat_history.append({"type": "ai", "content": answer})
            st.rerun()
    else:
        st.info("⚠️ Re-process documents to continue chatting.")
