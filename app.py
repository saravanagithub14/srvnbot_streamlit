import re
import os
import time
import json
import hashlib
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Tuple, Optional

import streamlit as st
from dotenv import load_dotenv

load_dotenv()

from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.prompts import ChatPromptTemplate
from langchain_community.vectorstores import FAISS
from langchain_community.document_loaders import PyPDFDirectoryLoader
from langchain_core.documents import Document

# ============================================================================
# CONFIGURATION
# ============================================================================

class Config:
    CV_DIR = "CV"
    VECTOR_STORE_PATH = "faiss_index"
    USER_ANSWERS_FILE = "user_answers.json"
    QUERY_CACHE_FILE = "query_cache.json"
    FEEDBACK_FILE = "feedback_log.json"

    LLM_MODEL = "llama-3.1-8b-instant"
    EMBEDDING_MODEL = "all-MiniLM-L6-v2"
    LLM_TEMPERATURE = 0

    CHUNK_SIZE = 500
    CHUNK_OVERLAP = 50
    SIMILARITY_THRESHOLD = 2.0
    USE_SIMILARITY_THRESHOLD = True
    CONFIDENCE_THRESHOLD = 70
    TOP_K_RESULTS = 3

    ENABLE_QUERY_CACHE = True
    CACHE_EXPIRY_HOURS = 24

    ENABLE_LLM_FALLBACK = True
    MAX_QUERY_LENGTH = 500
    DEBUG_MODE = True

    FALLBACK_STYLE_INSTRUCTION = (
        "Answer helpfully and concisely in a professional tone. "
        "Explain the concept clearly, as if speaking to a colleague who is unfamiliar with the topic."
    )


# ============================================================================
# PAGE CONFIGURATION
# ============================================================================

st.set_page_config(
    page_title="RAG Document Q&A - Enhanced",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        padding: 2rem; border-radius: 10px;
        color: white; text-align: center; margin-bottom: 2rem;
    }
    .status-box { padding: 1rem; border-radius: 5px; margin: 1rem 0; }
    .success-box { background-color: #d4edda; border-left: 5px solid #28a745; }
    .warning-box { background-color: #fff3cd; border-left: 5px solid #ffc107; }
    .info-box    { background-color: #d1ecf1; border-left: 5px solid #17a2b8; }
    .confidence-high   { color: #28a745; font-weight: bold; }
    .confidence-medium { color: #ffc107; font-weight: bold; }
    .confidence-low    { color: #dc3545; font-weight: bold; }
    .stButton button { width: 100%; }
</style>
""", unsafe_allow_html=True)


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def get_query_hash(query: str) -> str:
    return hashlib.md5(query.lower().strip().encode()).hexdigest()


def format_timestamp() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def load_json_file(filepath: str, default=None):
    """
    Load a JSON file safely.
      - Missing file    → returns default
      - Corrupted file  → warns, resets file to default, returns default
      - Other IO error  → warns, returns default
    """
    if default is None:
        default = {}
    path = Path(filepath)
    if not path.exists():
        return default
    try:
        with open(path, "r") as f:
            return json.load(f)
    except (json.JSONDecodeError, ValueError) as e:
        st.warning(f"Corrupted file '{filepath}' — resetting. ({e})")
        try:
            with open(path, "w") as f:
                json.dump(default, f)
        except IOError:
            pass
    except Exception as e:
        st.warning(f"Could not load '{filepath}': {e}")
    return default


def save_json_file(filepath: str, data):
    """Save any JSON-serialisable object to disk."""
    try:
        with open(filepath, "w") as f:
            json.dump(data, f, indent=2)
    except TypeError as e:
        st.error(f"Cannot serialise data for '{filepath}': {e}")
    except Exception as e:
        st.error(f"Error saving '{filepath}': {e}")


# ============================================================================
# SESSION STATE INITIALIZATION
# ============================================================================

def init_session_state():
    defaults = {
        "vectors":      None,
        "embeddings":   None,
        "llm":          None,
        "docs_loaded":  False,
        # dict: { question_str: {"answer": str, "timestamp": str} }
        "user_qa_pairs": load_json_file(Config.USER_ANSWERS_FILE, default={}),
        # dict: { hash_str: {"found": bool, "answer": str, "confidence": int,
        #                     "query_type": str, "timestamp": str} }
        # Document objects are NEVER stored here.
        "query_cache":  load_json_file(Config.QUERY_CACHE_FILE, default={}),
        # list of dicts — always a valid JSON array
        "feedback_log": load_json_file(Config.FEEDBACK_FILE, default=[]),
        "show_manage":  False,
        "last_query":   None,
        "processing":   False,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


# ============================================================================
# QUERY PREPROCESSING
# ============================================================================

def preprocess_query(query: str) -> str:
    """Clean whitespace and expand abbreviations. Called ONCE in main()."""
    query = " ".join(query.split())
    expansions = {
        r"\bexp\b":   "experience",
        r"\bedu\b":   "education",
        r"\byr\b":    "year",
        r"\byrs\b":   "years",
        r"\bcert\b":  "certification",
        r"\bcerts\b": "certifications",
        r"\btech\b":  "technology",
        r"\bmgmt\b":  "management",
        r"\bdev\b":   "development",
        r"\beng\b":   "engineering",
    }
    for abbr, full in expansions.items():
        query = re.sub(abbr, full, query, flags=re.IGNORECASE)
    return query


def classify_query_type(query: str) -> str:
    query_lower = query.lower()
    categories = {
        "experience": ["experience", "worked", "job", "position", "role", "employment", "company", "career"],
        "education":  ["education", "degree", "university", "college", "school", "graduated", "studied", "major"],
        "skills":     ["skill", "technology", "proficient", "programming", "language", "framework", "tool", "expertise"],
        "projects":   ["project", "built", "developed", "created", "implemented", "portfolio"],
        "contact":    ["contact", "email", "phone", "address", "reach", "linkedin", "github"],
        "summary":    ["summary", "about", "introduction", "profile", "overview", "who"],
    }
    scores = {cat: sum(1 for kw in kws if kw in query_lower) for cat, kws in categories.items()}
    best = max(scores, key=scores.get)
    return best if scores[best] > 0 else "general"


# ============================================================================
# ENVIRONMENT VALIDATION
# ============================================================================

def validate_environment() -> Tuple[List[str], Optional[str], Optional[str]]:
    errors = []
    groq_api_key = os.getenv("GROQ_API_KEY")
    if not groq_api_key:
        errors.append("GROQ_API_KEY not found in .env file")
    hf_token = os.getenv("HF_TOKEN")
    if not hf_token:
        errors.append("HF_TOKEN not found in .env file")
    cv_dir = Path(Config.CV_DIR)
    if not cv_dir.exists():
        errors.append(f"Directory '{Config.CV_DIR}' not found. Create it and add PDF files.")
    elif not list(cv_dir.glob("*.pdf")):
        errors.append(f"No PDF files found in '{Config.CV_DIR}' directory.")
    return errors, groq_api_key, hf_token


# ============================================================================
# MODEL INITIALIZATION
# API key read internally so @st.cache_resource stays stable.
# ============================================================================

@st.cache_resource
def initialize_llm() -> Optional[ChatGroq]:
    groq_api_key = os.getenv("GROQ_API_KEY")
    if not groq_api_key:
        return None
    try:
        return ChatGroq(
            groq_api_key=groq_api_key,
            model_name=Config.LLM_MODEL,
            temperature=Config.LLM_TEMPERATURE,
            streaming=True,
        )
    except Exception as e:
        st.error(f"Failed to initialize LLM: {e}")
        return None


@st.cache_resource
def initialize_embeddings() -> Optional[HuggingFaceEmbeddings]:
    try:
        return HuggingFaceEmbeddings(model_name=Config.EMBEDDING_MODEL)
    except Exception as e:
        st.error(f"Failed to initialize embeddings: {e}")
        return None


# ============================================================================
# VECTOR STORE MANAGEMENT
# ============================================================================

def load_vector_store() -> bool:
    try:
        if Path(Config.VECTOR_STORE_PATH).exists():
            if st.session_state.embeddings is None:
                st.session_state.embeddings = initialize_embeddings()
            st.session_state.vectors = FAISS.load_local(
                Config.VECTOR_STORE_PATH,
                st.session_state.embeddings,
                allow_dangerous_deserialization=True,
            )
            st.session_state.docs_loaded = True
            return True
    except Exception as e:
        st.warning(f"Could not load existing vector store: {e}")
    return False


def create_vector_embedding() -> bool:
    try:
        st.session_state.embeddings = initialize_embeddings()
        if st.session_state.embeddings is None:
            return False

        with st.spinner("📄 Loading PDF documents..."):
            loader = PyPDFDirectoryLoader(Config.CV_DIR)
            docs = loader.load()
            if not docs:
                st.error("No documents were loaded. Check your PDF files.")
                return False
            st.info(f"✓ Loaded {len(docs)} document(s)")

        with st.spinner("✂️ Splitting documents into chunks..."):
            splitter = RecursiveCharacterTextSplitter(
                chunk_size=Config.CHUNK_SIZE,
                chunk_overlap=Config.CHUNK_OVERLAP,
                separators=["\n\n", "\n", ".", "!", "?", ";", ",", " ", ""],
                length_function=len,
            )
            final_documents = splitter.split_documents(docs)
            st.info(f"✓ Created {len(final_documents)} text chunks")

        with st.spinner("🔮 Creating vector embeddings..."):
            st.session_state.vectors = FAISS.from_documents(
                final_documents, st.session_state.embeddings
            )
            st.session_state.vectors.save_local(Config.VECTOR_STORE_PATH)
            st.info(f"✓ Saved vector store to '{Config.VECTOR_STORE_PATH}'")

        st.session_state.docs_loaded = True
        return True

    except Exception as e:
        st.error(f"Error creating vector embeddings: {e}")
        st.exception(e)
        return False


# ============================================================================
# USER ANSWER MANAGEMENT
# ============================================================================

def save_user_answer(question: str, answer: str):
    st.session_state.user_qa_pairs[question] = {
        "answer":    answer,
        "timestamp": format_timestamp(),
    }
    save_json_file(Config.USER_ANSWERS_FILE, st.session_state.user_qa_pairs)

    if st.session_state.vectors is not None:
        synthetic_doc = Document(
            page_content=f"Question: {question}\n\nAnswer: {answer}",
            metadata={"source": "user_provided", "timestamp": format_timestamp(), "type": "qa_pair"},
        )
        st.session_state.vectors.add_documents([synthetic_doc])
        st.session_state.vectors.save_local(Config.VECTOR_STORE_PATH)


def check_user_answers(question: str) -> Optional[str]:
    """Return a saved answer (exact or case-insensitive match), or None."""
    if question in st.session_state.user_qa_pairs:
        return st.session_state.user_qa_pairs[question]["answer"]
    for q, data in st.session_state.user_qa_pairs.items():
        if q.lower().strip() == question.lower().strip():
            return data["answer"]
    return None


# ============================================================================
# QUERY CACHING
#
# Only these plain, JSON-serialisable fields are ever written to disk:
#   found       → bool
#   answer      → str
#   confidence  → int
#   query_type  → str
#   timestamp   → str
#
# Document objects (docs_with_scores / sources) are NEVER cached.
# ============================================================================

def get_cached_result(query: str) -> Optional[Dict]:
    if not Config.ENABLE_QUERY_CACHE:
        return None
    query_hash = get_query_hash(query)
    cached = st.session_state.query_cache.get(query_hash)
    if not cached:
        return None
    try:
        cached_time = datetime.strptime(cached["timestamp"], "%Y-%m-%d %H:%M:%S")
        age_hours = (datetime.now() - cached_time).total_seconds() / 3600
        if age_hours < Config.CACHE_EXPIRY_HOURS:
            return cached
        del st.session_state.query_cache[query_hash]
    except (KeyError, ValueError):
        st.session_state.query_cache.pop(query_hash, None)
    return None


def cache_query_result(
    query: str,
    answer: str,
    confidence: int,
    query_type: str,
    found: bool,
):
    """Write only serialisable primitives — never Document objects."""
    if not Config.ENABLE_QUERY_CACHE:
        return
    query_hash = get_query_hash(query)
    st.session_state.query_cache[query_hash] = {
        "found":      bool(found),
        "answer":     str(answer),
        "confidence": int(confidence),
        "query_type": str(query_type),
        "timestamp":  format_timestamp(),
    }
    save_json_file(Config.QUERY_CACHE_FILE, st.session_state.query_cache)


# ============================================================================
# CONFIDENCE SCORING
# ============================================================================

def calculate_confidence(docs_with_scores: List[Tuple], response_text: str) -> int:
    """
    FAISS L2 distance → 0-100% confidence.
      distance 0.0 → 100%
      distance 2.0 →   0%
    """
    if not docs_with_scores:
        return 0
    best_score = min(score for _, score in docs_with_scores)
    similarity_confidence = max(0.0, 100.0 - (best_score / 2.0) * 100.0)

    uncertain_phrases = [
        "might", "possibly", "unclear", "seems like", "appears to",
        "may be", "could be", "not sure", "uncertain", "perhaps",
    ]
    confident_phrases = [
        "specifically", "clearly", "definitely", "according to",
        "stated that", "indicates", "shows that",
    ]
    uncertainty_penalty = sum(5 for p in uncertain_phrases if p in response_text.lower())
    confidence_boost    = sum(5 for p in confident_phrases  if p in response_text.lower())

    return max(0, min(100, int(similarity_confidence - uncertainty_penalty + confidence_boost)))


# ============================================================================
# RAG PIPELINE
# ============================================================================

def improved_rag_search(clean_query: str) -> Dict:
    """
    Vector similarity search. Expects a pre-processed query.
    Returns a dict whose 'docs_with_scores' key holds Document objects in memory
    only — they are stripped before anything is written to disk.
    """
    cached = get_cached_result(clean_query)
    if cached:
        # Don't serve low-confidence cached results — re-run the search instead
        if cached.get("confidence", 0) >= Config.CONFIDENCE_THRESHOLD:
            cached["from_cache"] = True
            return cached
        else:
            # Remove the bad cache entry so it gets regenerated
            query_hash = get_query_hash(clean_query)
            st.session_state.query_cache.pop(query_hash, None)
            save_json_file(Config.QUERY_CACHE_FILE, st.session_state.query_cache)

    query_type = classify_query_type(clean_query)

    docs_with_scores = st.session_state.vectors.similarity_search_with_score(
        clean_query, k=Config.TOP_K_RESULTS
    )

    if Config.DEBUG_MODE:
        st.write("🔍 **Debug — Similarity Scores:**")
        for i, (_, score) in enumerate(docs_with_scores):
            included = not Config.USE_SIMILARITY_THRESHOLD or score <= Config.SIMILARITY_THRESHOLD
            st.write(f"  Doc {i+1}: {score:.4f} — {'✅ INCLUDED' if included else '❌ EXCLUDED'}")

    if Config.USE_SIMILARITY_THRESHOLD:
        relevant_docs = [
            (doc, score) for doc, score in docs_with_scores
            if score <= Config.SIMILARITY_THRESHOLD
        ]
    else:
        relevant_docs = docs_with_scores

    if not relevant_docs:
        return {
            "found":             False,
            "answer":            None,
            "confidence":        0,
            "query_type":        query_type,
            "trigger_user_input": True,
            "reason":            (
                f"No relevant documents found within similarity threshold "
                f"({Config.SIMILARITY_THRESHOLD})"
            ),
        }

    return {
        "found":             True,
        "docs_with_scores":  relevant_docs,   # in-memory only, never written to disk
        "query_type":        query_type,
        "trigger_user_input": False,
    }


def generate_answer_with_llm(docs_with_scores: List[Tuple], query: str) -> Dict:
    """Stream an answer from the LLM using retrieved context."""
    context = "\n\n".join(
        f"[Document {i+1}]:\n{doc.page_content}"
        for i, (doc, _) in enumerate(docs_with_scores)
    )

    prompt = ChatPromptTemplate.from_template("""You are Saravana Perumal R. — a Data Scientist and AI practitioner. Answer every question as yourself, in first person.

- Use "I", "my", "me" — you are speaking as Saravana, not about him.
- Speak naturally and conversationally, like you're chatting with someone who just asked about you.
- No bullet points, no headers — just warm, flowing sentences.
- Base your answer on the context provided, but phrase it in your own voice, don't quote it directly.
- Never say "according to my CV" or "my documents say" — just speak naturally as yourself.
- If the context has absolutely nothing relevant, respond with exactly: INFORMATION_NOT_FOUND

Context:
{context}

Question: {question}

Answer:""")

    formatted_prompt = prompt.format(context=context, question=query)
    response_placeholder = st.empty()
    full_response = ""

    try:
        for chunk in st.session_state.llm.stream(formatted_prompt):
            full_response += chunk.content
            response_placeholder.markdown(f"💬 {full_response}▌")
        response_placeholder.markdown(f"💬 {full_response}")
    except Exception as e:
        st.error(f"Error generating response: {e}")
        return {"found": False, "answer": None, "confidence": 0}

    if "INFORMATION_NOT_FOUND" in full_response or "information is not available" in full_response.lower():
        return {
            "found":             False,
            "answer":            full_response,
            "confidence":        0,
            "trigger_user_input": True,
            "reason":            "LLM could not confidently answer from context",
        }

    confidence = calculate_confidence(docs_with_scores, full_response)
    return {
        "found":      True,
        "answer":     full_response,
        "confidence": confidence,
        "sources":    docs_with_scores,   # in-memory only
    }


def answer_from_llm_knowledge(query: str) -> Dict:
    """Fallback: answer from general LLM knowledge."""
    try:
        prompt_text = (
            "You are a friendly, witty teacher who makes complex topics easy and fun.\n\n"
            "Someone just asked you a question that isn't in your documents, so say exactly this first:\n"
            "'Hmm, I don't have that in my notes right now — but let me explain it for you!'\n\n"
            "Then explain the topic:\n"
            "- Like you're explaining to a curious 10-year-old\n"
            "- Use real-life analogies and everyday examples\n"
            "- Add a Gen Z reference, pop culture moment, or a fun comparison (Marvel, TikTok, sports, food — whatever fits)\n"
            "- Keep it short, crisp, and fun — 2 to 3 paragraphs max\n"
            "- No bullet points, just flowing conversational sentences\n\n"
            f"Question: {query}\n\nAnswer:"
        )
        response_placeholder = st.empty()
        full_response = ""

        with st.spinner("🤖 Searching general knowledge..."):
            for chunk in st.session_state.llm.stream(prompt_text):
                full_response += chunk.content
                response_placeholder.markdown(full_response + "▌")

        response_placeholder.markdown(full_response)
        return {"success": True, "explanation": full_response}

    except Exception as e:
        return {"success": False, "error": str(e)}


# ============================================================================
# FEEDBACK SYSTEM
# Stored as a JSON array — always valid for json.load().
# ============================================================================

def log_feedback(query: str, response: str, helpful: bool):
    if not isinstance(st.session_state.feedback_log, list):
        st.session_state.feedback_log = []
    st.session_state.feedback_log.append({
        "query":     query,
        "response":  response,
        "helpful":   helpful,
        "timestamp": format_timestamp(),
    })
    save_json_file(Config.FEEDBACK_FILE, st.session_state.feedback_log)


# ============================================================================
# UI COMPONENTS
# ============================================================================

def render_confidence_badge(confidence: int) -> str:
    if confidence >= 80:
        css, emoji, label = "confidence-high",   "🟢", "High"
    elif confidence >= 50:
        css, emoji, label = "confidence-medium", "🟡", "Medium"
    else:
        css, emoji, label = "confidence-low",    "🔴", "Low"
    return f'{emoji} <span class="{css}">Confidence: {confidence}% ({label})</span>'


def render_manage_answers():
    st.markdown("---")
    st.subheader("📋 Manage User-Provided Answers")

    if not st.session_state.user_qa_pairs:
        st.info(
            "💡 No user-provided answers yet. When the system cannot find information "
            "in your documents, you can provide answers that will be integrated into the knowledge base."
        )
        return

    st.write(f"**Total saved answers: {len(st.session_state.user_qa_pairs)}**")
    st.caption("These answers are integrated into the vector database and will be used for future queries.")
    st.markdown("---")

    for question, data in st.session_state.user_qa_pairs.items():
        with st.expander(f"❓ {question[:100]}{'...' if len(question) > 100 else ''}"):
            st.write("**Answer:**")
            st.info(data["answer"])
            st.caption(f"📅 Added: {data['timestamp']}")
            col1, _ = st.columns([1, 4])
            with col1:
                if st.button("🗑️ Delete", key=f"del_{hash(question)}", use_container_width=True):
                    del st.session_state.user_qa_pairs[question]
                    save_json_file(Config.USER_ANSWERS_FILE, st.session_state.user_qa_pairs)
                    st.success("Answer deleted!")
                    time.sleep(0.5)
                    st.rerun()

    st.markdown("---")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🗑️ Clear All Answers", type="secondary", use_container_width=True):
            st.session_state.user_qa_pairs = {}
            save_json_file(Config.USER_ANSWERS_FILE, st.session_state.user_qa_pairs)
            st.success("All answers cleared!")
            time.sleep(0.5)
            st.rerun()
    with col2:
        if st.button("🔄 Rebuild Vector Store", type="primary", use_container_width=True):
            if create_vector_embedding():
                st.success("Vector store rebuilt successfully!")
                time.sleep(1)
                st.rerun()


def render_sidebar():
    with st.sidebar:
        st.header("⚙️ Configuration")
        errors, groq_api_key, hf_token = validate_environment()

        if errors:
            st.error("**Configuration Issues:**")
            for error in errors:
                st.write(f"❌ {error}")
            st.info(
                "💡 **Setup Instructions:**\n"
                "1. Create `.env` file with:\n"
                "   - GROQ_API_KEY=your_key\n"
                "   - HF_TOKEN=your_token\n"
                "2. Create `CV` folder\n"
                "3. Add PDF files"
            )
            return None, None

        st.success("✅ Configuration validated")

        if st.session_state.llm is None:
            st.session_state.llm = initialize_llm()

        st.markdown("---")
        st.subheader("📄 Document Processing")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🔄 Load Existing", use_container_width=True):
                if load_vector_store():
                    st.success("✅ Loaded!")
                    time.sleep(1)
                    st.rerun()
                else:
                    st.warning("No existing vector store found")
        with col2:
            if st.button("🆕 Create New", use_container_width=True):
                if create_vector_embedding():
                    st.success("✅ Created!")
                    time.sleep(1)
                    st.rerun()

        if st.session_state.docs_loaded:
            st.markdown('<div class="status-box success-box">✅ Documents loaded and ready</div>',
                        unsafe_allow_html=True)
        else:
            st.markdown('<div class="status-box warning-box">⚠️ Documents not loaded</div>',
                        unsafe_allow_html=True)

        if Config.ENABLE_LLM_FALLBACK:
            st.markdown('<div class="status-box info-box">🤖 LLM Fallback: Enabled</div>',
                        unsafe_allow_html=True)

        st.markdown("---")
        st.subheader("📊 System Info")
        st.write(f"**Model:** {Config.LLM_MODEL}")
        st.write(f"**Embeddings:** {Config.EMBEDDING_MODEL}")
        st.write(f"**Chunk size:** {Config.CHUNK_SIZE}")
        st.write(f"**Similarity threshold:** {Config.SIMILARITY_THRESHOLD}")
        st.write(f"**Top-K results:** {Config.TOP_K_RESULTS}")
        st.write(f"**Debug mode:** {'On' if Config.DEBUG_MODE else 'Off'}")

        if Config.ENABLE_QUERY_CACHE:
            st.write(f"**Cached queries:** {len(st.session_state.query_cache)}")
            if st.button("🗑️ Clear Cache", use_container_width=True):
                st.session_state.query_cache = {}
                save_json_file(Config.QUERY_CACHE_FILE, {})
                st.success("Cache cleared!")
                time.sleep(0.5)
                st.rerun()

        if st.session_state.user_qa_pairs:
            st.markdown("---")
            st.subheader("📚 Your Answers")
            st.write(f"**{len(st.session_state.user_qa_pairs)}** saved answer(s)")
            if st.button("👁️ View/Manage", use_container_width=True):
                st.session_state.show_manage = not st.session_state.show_manage
                st.rerun()

        st.markdown("---")
        st.subheader("ℹ️ About")
        st.caption(
            "**Enhanced RAG System Features:**\n"
            "- ✅ Similarity threshold filtering\n"
            "- ✅ Confidence scoring (bounded formula)\n"
            "- ✅ Query caching (serialisable-only)\n"
            "- ✅ User answer integration\n"
            "- ✅ Persistent vector storage\n"
            "- ✅ Streaming responses\n"
            "- ✅ Single-pass query preprocessing\n"
            "- ✅ LLM knowledge fallback\n"
            "- ✅ Self-healing corrupted JSON files\n"
            "- ✅ Proper JSON feedback log\n"
        )

        return groq_api_key, hf_token


# ============================================================================
# MAIN APPLICATION
# ============================================================================

def main():
    init_session_state()

    st.markdown("""
    <div class="main-header">
        <h1>🚀 Enhanced RAG Document Q&A</h1>
        <p>Intelligent document search with confidence scoring and user knowledge integration</p>
    </div>
    """, unsafe_allow_html=True)

    groq_api_key, hf_token = render_sidebar()
    if groq_api_key is None:
        return

    if st.session_state.show_manage:
        render_manage_answers()
        return

    st.subheader("💬 Ask Questions About Your Documents")

    col1, col2 = st.columns([4, 1])
    with col1:
        user_prompt = st.text_input(
            "Enter your query:",
            placeholder="e.g., What programming languages does the candidate know?",
            help=f"Ask questions about your PDF documents (max {Config.MAX_QUERY_LENGTH} chars)",
            key="query_input",
            max_chars=Config.MAX_QUERY_LENGTH,
        )
    with col2:
        st.write("")
        st.write("")
        search_button = st.button("🔍 Search", use_container_width=True, type="primary")

    if not (search_button and user_prompt):
        return

    if not st.session_state.docs_loaded:
        st.warning("⚠️ Please load documents first using the sidebar.")
        return

    # Preprocess ONCE — passed to all downstream functions
    clean_query = preprocess_query(user_prompt.strip())

    # Check user-provided answers before hitting the vector store
    user_answer = check_user_answers(clean_query)
    if user_answer:
        st.success("📌 Found a previously saved answer for this question:")
        st.markdown(user_answer)
        return

    st.session_state.processing = True
    try:
        with st.status("Processing your query...", expanded=True) as status:
            st.write("🔎 Searching documents...")
            search_result = improved_rag_search(clean_query)

            if search_result.get("from_cache"):
                st.write("📦 Retrieved from cache!")
                status.update(label="✅ Retrieved from cache!", state="complete")
            else:
                if search_result["found"] and not search_result.get("trigger_user_input"):
                    st.write("🤖 Generating answer...")
                    answer_result = generate_answer_with_llm(
                        search_result["docs_with_scores"], user_prompt
                    )
                    search_result.update(answer_result)
                status.update(label="✅ Processing complete!", state="complete")

        st.markdown("---")

        if search_result["found"] and search_result.get("answer"):
            confidence  = search_result.get("confidence", 0)
            answer_text = search_result["answer"]
            query_type  = search_result.get("query_type", "general")

            st.markdown(render_confidence_badge(confidence), unsafe_allow_html=True)
            st.markdown("---")
            st.subheader("📝 Answer")

            if confidence < Config.CONFIDENCE_THRESHOLD:
                st.warning(
                    f"⚠️ Low confidence ({confidence}% — below threshold of "
                    f"{Config.CONFIDENCE_THRESHOLD}%). Please verify this information."
                )

            if query_type != "general":
                st.caption(f"📂 Query Type: {query_type.title()}")

            if search_result.get("from_cache"):
                st.info("📦 This result was retrieved from cache")
            else:
                # Cache only plain serialisable fields — never Document objects
                cache_query_result(
                    clean_query,
                    answer_text,
                    confidence,
                    query_type,
                    found=True,
                )

            st.markdown("---")
            st.write("**Was this answer helpful?**")
            c1, c2, _ = st.columns([1, 1, 4])
            with c1:
                if st.button("👍 Yes", use_container_width=True):
                    log_feedback(user_prompt, answer_text, True)
                    st.success("Thanks for your feedback!")
            with c2:
                if st.button("👎 No", use_container_width=True):
                    log_feedback(user_prompt, answer_text, False)
                    st.info("Thanks! We'll use this to improve.")

            if "sources" in search_result:
                with st.expander("📄 View Source Documents", expanded=False):
                    for i, (doc, score) in enumerate(search_result["sources"]):
                        st.markdown(f"**Source {i+1}** (Similarity score: {score:.4f})")
                        preview = doc.page_content
                        st.text(preview[:500] + ("..." if len(preview) > 500 else ""))
                        if hasattr(doc, "metadata") and doc.metadata:
                            src = doc.metadata.get("source", "Unknown")
                            label = ("📌 Source: User-provided"
                                     if src == "user_provided"
                                     else f"📎 Source: {src}")
                            st.caption(label)
                        st.markdown("---")

        else:
            st.warning("📭 No relevant information found in documents")
            st.write(f"**Reason:** {search_result.get('reason', 'Unknown')}")

            if Config.ENABLE_LLM_FALLBACK:
                st.markdown("---")
                st.info("🤖 **Searching general knowledge for an answer...**")
                llm_result = answer_from_llm_knowledge(user_prompt)

                if llm_result["success"]:
                    st.markdown("---")
                    st.subheader("🤖 General Knowledge Answer")
                    st.write(llm_result["explanation"])
                    st.markdown("---")
                    c1, c2 = st.columns(2)
                    with c1:
                        if st.button("💾 Save to Knowledge Base", use_container_width=True, type="primary"):
                            save_user_answer(user_prompt, llm_result["explanation"])
                            st.success("✅ Saved! Future queries will use this answer.")
                            time.sleep(1)
                            st.rerun()
                    with c2:
                        if st.button("👍 Helpful", use_container_width=True):
                            log_feedback(user_prompt, llm_result["explanation"], True)
                            st.success("Thanks for the feedback!")
                else:
                    st.error(f"❌ Could not generate explanation: {llm_result.get('error', 'Unknown error')}")
            else:
                st.info(
                    "💡 LLM fallback is disabled. "
                    "Enable it in Config to answer questions outside your documents."
                )

    except Exception as e:
        st.error(f"❌ Error processing query: {e}")
        with st.expander("🐛 Debug Information"):
            st.exception(e)
    finally:
        st.session_state.processing = False


if __name__ == "__main__":
    main()