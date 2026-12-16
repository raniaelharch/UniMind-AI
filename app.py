
import sys
import html
from pathlib import Path
from datetime import datetime

import streamlit as st

# =========================================================
# 1. CONFIGURATION
# =========================================================

PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))

from backend.rag.rag_engine import RAGEngine

st.set_page_config(
    page_title="UniMind AI | Innovation Campus",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

RAW_DIR = PROJECT_ROOT / "data" / "raw"

SUPPORTED_EXTENSIONS = ["pdf", "docx", "txt", "html", "htm"]

INSTITUTIONS = {
    "EMSI": "EMSI",
    "Université Hassan II": "Universities/UH2C",
    "Université Internationale de Rabat": "Universities/UIR"
}

# =========================================================
# 2. DESIGN SYSTEM
# =========================================================

st.markdown("""
<style>

/* GLOBAL */

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap');

:root {
    --navy: #071426;
    --navy2: #0B1D35;
    --blue: #176B9B;
    --cyan: #25D9D0;
    --green: #70E0A0;
    --white: #F4F8FC;
    --muted: #91A7BC;
    --panel: rgba(17, 39, 64, 0.88);
}

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background:
        radial-gradient(ellipse at 10% 0%, rgba(23,107,155,.22), transparent 35%),
        radial-gradient(ellipse at 90% 20%, rgba(37,217,208,.10), transparent 32%),
        linear-gradient(135deg, #061222 0%, #091A30 50%, #071426 100%);
    color: var(--white);
}

/* MAIN CONTENT */

.block-container {
    max-width: 1450px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

/* SIDEBAR */

section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #08182B 0%, #0C213A 100%);
    border-right: 1px solid rgba(77, 184, 204, .18);
}

section[data-testid="stSidebar"] > div {
    padding-top: 1.5rem;
}

section[data-testid="stSidebar"] * {
    color: #EAF4FA;
}

section[data-testid="stSidebar"] button {
    border: 1px solid rgba(110, 180, 210, .12);
    background: rgba(255,255,255,.035);
    border-radius: 12px;
    min-height: 43px;
    text-align: left;
    transition: .2s ease;
}

section[data-testid="stSidebar"] button:hover {
    border-color: var(--cyan);
    background: rgba(37,217,208,.10);
    transform: translateX(3px);
}

/* BUTTONS */

.stButton > button {
    border-radius: 12px;
    min-height: 46px;
    border: 1px solid rgba(37,217,208,.35);
    background: linear-gradient(110deg, #12618D, #087E85);
    color: white;
    font-weight: 700;
    transition: all .2s ease;
}

.stButton > button:hover {
    border-color: #70E0A0;
    color: white;
    box-shadow: 0 0 22px rgba(37,217,208,.20);
    transform: translateY(-2px);
}

/* INPUTS */

.stTextInput input,
.stTextArea textarea,
.stSelectbox div[data-baseweb="select"] {
    background: #102740 !important;
    color: white !important;
    border-color: rgba(111,184,211,.25) !important;
    border-radius: 11px !important;
}

.stTextInput input:focus,
.stTextArea textarea:focus {
    border-color: var(--cyan) !important;
    box-shadow: 0 0 0 1px var(--cyan) !important;
}

[data-testid="stChatInput"] {
    background: #102740 !important;
    border: 1px solid rgba(37,217,208,.30) !important;
    border-radius: 16px !important;
}

/* TYPOGRAPHY */

h1, h2, h3, h4 {
    color: #F3FAFF !important;
    letter-spacing: -0.6px;
}

p, label, .stMarkdown {
    color: #D4E2EF;
}

.small-muted {
    color: #91A7BC;
    font-size: 13px;
}

/* LOGO */

.logo-container {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 12px;
}

.logo-symbol {
    width: 54px;
    height: 54px;
    border-radius: 17px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: linear-gradient(135deg, #0E5D83, #0AA99B);
    box-shadow: 0 0 25px rgba(37,217,208,.25);
    font-size: 27px;
    font-weight: 900;
    color: white;
}

.logo-name {
    font-size: 25px;
    font-weight: 900;
    letter-spacing: -1px;
    color: white;
}

.logo-subtitle {
    color: #6FE0C6;
    font-size: 9px;
    letter-spacing: 2.2px;
    font-weight: 800;
}

/* HERO */

.hero {
    position: relative;
    overflow: hidden;
    padding: 38px 40px;
    border-radius: 25px;
    border: 1px solid rgba(37,217,208,.25);
    background:
        radial-gradient(circle at 85% 20%, rgba(37,217,208,.19), transparent 25%),
        radial-gradient(circle at 70% 100%, rgba(23,107,155,.35), transparent 45%),
        linear-gradient(115deg, #102944, #0A1B30);
    box-shadow: 0 18px 60px rgba(0,0,0,.20);
    margin-bottom: 27px;
}

.hero-kicker {
    color: #6DE4D3;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 3px;
    text-transform: uppercase;
}

.hero-title {
    color: #FFFFFF;
    font-size: clamp(32px, 4vw, 52px);
    line-height: 1.08;
    font-weight: 900;
    margin-top: 15px;
    letter-spacing: -2px;
}

.hero-title span {
    background: linear-gradient(90deg, #5BE3D1, #8CE9A7);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.hero-description {
    color: #B5C9D9;
    font-size: 15px;
    line-height: 1.8;
    max-width: 690px;
    margin-top: 15px;
}

.hero-orbit {
    font-size: 100px;
    text-align: center;
    opacity: .85;
    filter: drop-shadow(0 0 22px rgba(37,217,208,.45));
}

/* CARDS */

.panel {
    background: linear-gradient(145deg, rgba(20,47,74,.96), rgba(11,29,49,.96));
    border: 1px solid rgba(105,173,202,.19);
    border-radius: 18px;
    padding: 22px;
    min-height: 150px;
    box-shadow: 0 12px 30px rgba(0,0,0,.12);
}

.panel:hover {
    border-color: rgba(37,217,208,.48);
}

.panel-icon {
    font-size: 27px;
    margin-bottom: 13px;
}

.panel-title {
    font-size: 17px;
    font-weight: 800;
    color: #F3FAFF;
    margin-bottom: 8px;
}

.panel-description {
    font-size: 12px;
    color: #9FB5C9;
    line-height: 1.7;
}

.section-label {
    color: #64DCCB;
    font-size: 11px;
    letter-spacing: 2px;
    font-weight: 800;
    text-transform: uppercase;
    margin-bottom: 9px;
}

.section-heading {
    font-size: 26px;
    font-weight: 900;
    margin-bottom: 17px;
}

/* METRICS */

.metric {
    padding: 18px 20px;
    border-radius: 16px;
    background: rgba(17,42,67,.9);
    border: 1px solid rgba(105,173,202,.17);
}

.metric-label {
    font-size: 11px;
    color: #9FB5C9;
    letter-spacing: 1px;
    text-transform: uppercase;
}

.metric-value {
    font-size: 29px;
    color: #6DE4D3;
    font-weight: 900;
    margin-top: 7px;
}

/* SOURCE */

.source-card {
    padding: 14px 17px;
    margin: 8px 0;
    background: rgba(16,42,67,.9);
    border: 1px solid rgba(105,173,202,.16);
    border-left: 3px solid #36C9B8;
    border-radius: 10px;
    color: #D8E8F4;
    font-size: 12px;
    line-height: 1.8;
}

/* BADGES */

.status-pill {
    display: inline-block;
    padding: 7px 12px;
    border: 1px solid rgba(100,224,166,.30);
    background: rgba(100,224,166,.09);
    color: #83E7B0;
    border-radius: 30px;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 1px;
}

/* CHAT */

[data-testid="stChatMessage"] {
    background: rgba(16,39,63,.65);
    border: 1px solid rgba(105,173,202,.13);
    border-radius: 16px;
    padding: 14px;
}

/* DIVIDER */

hr {
    border-color: rgba(105,173,202,.16);
}

/* FOOTER */

.footer {
    margin-top: 50px;
    padding: 20px;
    text-align: center;
    border-top: 1px solid rgba(105,173,202,.15);
    color: #718BA2;
    font-size: 11px;
    letter-spacing: 1px;
}

</style>
""", unsafe_allow_html=True)


# =========================================================
# 3. LOGO AND REUSABLE COMPONENTS
# =========================================================

def render_logo():
    st.markdown("""
    <div class="logo-container">
        <div class="logo-symbol">U</div>
        <div>
            <div class="logo-name">UniMind AI</div>
            <div class="logo-subtitle">INTELLIGENCE • INNOVATION • CAMPUS</div>
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_hero(kicker, title, description, icon="🧠"):
    col1, col2 = st.columns([4, 1])

    with col1:
        st.markdown(f"""
        <div class="hero">
            <div class="hero-kicker">{kicker}</div>
            <div class="hero-title">{title}</div>
            <div class="hero-description">{description}</div>
            <br>
            <span class="status-pill">● LOCAL AI ECOSYSTEM</span>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(
            f'<div class="hero-orbit">{icon}</div>',
            unsafe_allow_html=True
        )


def render_section(title, subtitle=None):
    st.markdown(f"""
    <div class="section-label">UNIMIND AI / CAMPUS</div>
    <div class="section-heading">{title}</div>
    """, unsafe_allow_html=True)

    if subtitle:
        st.caption(subtitle)


def render_card(icon, title, description):
    st.markdown(f"""
    <div class="panel">
        <div class="panel-icon">{icon}</div>
        <div class="panel-title">{title}</div>
        <div class="panel-description">{description}</div>
    </div>
    """, unsafe_allow_html=True)


def render_sources(sources):
    if not sources:
        st.info("Aucune source documentaire retournée.")
        return

    st.markdown("#### 📚 Sources documentaires")

    for index, source in enumerate(sources, start=1):
        document = html.escape(str(source.get("document", "Document")))
        institution = html.escape(str(source.get("institution", "Non précisée")))
        page = source.get("page")
        score = source.get("score")

        page_text = str(page) if page else "Non précisée"
        score_text = f"{float(score):.4f}" if isinstance(
            score, (int, float)
        ) else "Non disponible"

        st.markdown(f"""
        <div class="source-card">
            <strong>[SOURCE {index}] {document}</strong><br>
            Institution : {institution}<br>
            Page : {page_text} &nbsp; | &nbsp;
            Score : {score_text}
        </div>
        """, unsafe_allow_html=True)


# =========================================================
# 4. BACKEND CONNECTION
# =========================================================

@st.cache_resource
def get_rag_engine():
    return RAGEngine()


def ask_unimind(question, institution=None):
    rag = get_rag_engine()

    return rag.ask(
        question=question,
        institution=institution,
        top_k=5
    )


def launch_assistant(prompt):
    st.session_state.pending_prompt = prompt
    st.session_state.page = "AI Assistant"
    st.rerun()


# =========================================================
# 5. SESSION STATE
# =========================================================

if "page" not in st.session_state:
    st.session_state.page = "Dashboard"

if "messages" not in st.session_state:
    st.session_state.messages = []

if "pending_prompt" not in st.session_state:
    st.session_state.pending_prompt = None

if "institution" not in st.session_state:
    st.session_state.institution = "EMSI"


# =========================================================
# 6. SIDEBAR NAVIGATION
# =========================================================

with st.sidebar:

    render_logo()

    st.markdown(
        '<div class="small-muted">YOUR INTELLIGENT UNIVERSITY PLATFORM</div>',
        unsafe_allow_html=True
    )

    st.markdown("---")

    st.markdown('<div class="section-label">MAIN WORKSPACE</div>',
                unsafe_allow_html=True)

    pages = [
        ("⌂", "Dashboard"),
        ("✦", "AI Assistant"),
        ("⌘", "Research Lab"),
        ("◈", "Innovation Hub"),
        ("▤", "Document Center"),
        ("▥", "Analytics"),
        ("➤", "Career & PFE")
    ]

    for icon, page in pages:
        label = f"{icon}   {page}"

        if st.button(
            label,
            key=f"nav_{page}",
            use_container_width=True
        ):
            st.session_state.page = page
            st.rerun()

    st.markdown("---")

    st.markdown('<div class="section-label">KNOWLEDGE SCOPE</div>',
                unsafe_allow_html=True)

    institution_options = [
        "EMSI",
        "Université Hassan II",
        "Université Internationale de Rabat"
    ]

    selected_institution = st.selectbox(
        "Institution",
        institution_options,
        index=institution_options.index(st.session_state.institution)
    )

    st.session_state.institution = selected_institution

    st.markdown("---")

    st.markdown("""
    <div class="panel">
        <div class="panel-icon">⚡</div>
        <div class="panel-title">Local AI Core</div>
        <div class="panel-description">
            Architecture locale<br>
            Ollama • RAG • Qdrant<br>
            Multilingual embeddings
        </div>
        <br>
        <span class="status-pill">PRIVACY FIRST</span>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(
        '<div class="small-muted">UniMind AI • Innovation Campus<br>Version 1.0</div>',
        unsafe_allow_html=True
    )


# =========================================================
# 7. DASHBOARD
# =========================================================

if st.session_state.page == "Dashboard":

    render_hero(
        "EMSI INSPIRED • NEXT GENERATION CAMPUS",
        'Think beyond limits.<br><span>Discover UniMind AI.</span>',
        "An intelligent university ecosystem designed to connect academic knowledge, "
        "research, innovation and student success.",
        "🧠"
    )

    render_section(
        "Your innovation workspace",
        "Explore the intelligent services available in your university ecosystem."
    )

    cards = [
        ("🧠", "AI Assistant",
         "Ask academic questions and receive answers grounded in indexed documents."),
        ("🔬", "Research Lab",
         "Explore university knowledge and conduct focused documentary research."),
        ("🚀", "Innovation Hub",
         "Access intelligent tools and discover new ways to use university knowledge."),
        ("📚", "Document Center",
         "Manage and index your university documents."),
        ("📊", "Analytics",
         "Explore the local document corpus and its distribution."),
        ("🎯", "Career & PFE",
         "Explore internship, final-year project and career-related questions.")
    ]

    for row in range(0, len(cards), 3):
        columns = st.columns(3)

        for column, card in zip(columns, cards[row:row + 3]):
            with column:
                render_card(*card)

    st.markdown("<br>", unsafe_allow_html=True)

    render_section("Quick access")

    quick_columns = st.columns(3)

    with quick_columns[0]:
        if st.button("✦ Ask UniMind AI", use_container_width=True):
            st.session_state.page = "AI Assistant"
            st.rerun()

    with quick_columns[1]:
        if st.button("🔬 Open Research Lab", use_container_width=True):
            st.session_state.page = "Research Lab"
            st.rerun()

    with quick_columns[2]:
        if st.button("📚 Manage documents", use_container_width=True):
            st.session_state.page = "Document Center"
            st.rerun()

    st.markdown("""
    <div class="footer">
        UNIMIND AI • INTELLIGENCE FOR THE CAMPUS OF TOMORROW
    </div>
    """, unsafe_allow_html=True)


# =========================================================
# 8. AI ASSISTANT
# =========================================================

elif st.session_state.page == "AI Assistant":

    render_hero(
        "UNIMIND INTELLIGENCE ENGINE",
        'Meet your <span>AI Assistant.</span>',
        "A multilingual academic assistant powered by your local RAG architecture. "
        "Ask questions and explore the knowledge contained in your documents.",
        "🤖"
    )

    render_section("Conversation workspace")

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

            if message.get("sources"):
                render_sources(message["sources"])

    pending = st.session_state.pending_prompt

    if pending:
        st.session_state.pending_prompt = None
        question = pending
    else:
        question = st.chat_input(
            "Ask anything about your university, studies or projects..."
        )

    if question:

        st.session_state.messages.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):

            with st.spinner("UniMind AI is analyzing your question..."):

                try:
                    result = ask_unimind(
                        question,
                        institution=st.session_state.institution
                    )

                    answer = result.get(
                        "answer",
                        "No answer was returned by the RAG engine."
                    )

                    sources = result.get("sources", [])

                    st.markdown(answer)
                    render_sources(sources)

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer,
                        "sources": sources
                    })

                except Exception as error:
                    st.error(f"Erreur du moteur RAG : {error}")

    if st.button("＋ New conversation"):
        st.session_state.messages = []
        st.rerun()


# =========================================================
# 9. RESEARCH LAB
# =========================================================

elif st.session_state.page == "Research Lab":

    render_hero(
        "ADVANCED KNOWLEDGE DISCOVERY",
        'Welcome to the <span>Research Lab.</span>',
        "Investigate academic documents using hybrid retrieval and your local language model.",
        "🔬"
    )

    render_section("Research console")

    research_question = st.text_area(
        "Research question",
        placeholder="Example: Compare the academic programs and learning paths...",
        height=120
    )

    col1, col2 = st.columns([1, 1])

    with col1:
        research_institution = st.selectbox(
            "Research scope",
            ["EMSI", "Université Hassan II",
             "Université Internationale de Rabat"],
            key="research_scope"
        )

    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        run_research = st.button(
            "⚡ Launch research",
            use_container_width=True
        )

    if run_research and research_question.strip():

        with st.spinner("Searching and analyzing relevant documents..."):

            try:
                result = ask_unimind(
                    research_question,
                    institution=research_institution
                )

                st.markdown("### Research findings")
                st.markdown(result.get("answer", "No answer returned."))

                render_sources(result.get("sources", []))

            except Exception as error:
                st.error(f"Research error: {error}")

    elif run_research:
        st.warning("Please enter a research question.")


# =========================================================
# 10. INNOVATION HUB
# =========================================================

elif st.session_state.page == "Innovation Hub":

    render_hero(
        "IDEAS • EXPERIMENTS • DISCOVERY",
        'Enter the <span>Innovation Hub.</span>',
        "An interactive space to explore the possibilities of university knowledge "
        "and artificial intelligence.",
        "🚀"
    )

    render_section("Innovation modules")

    modules = [
        (
            "🧬",
            "Academic Intelligence",
            "Explore programs, modules, prerequisites and academic pathways.",
            "Quels sont les parcours académiques disponibles à l'EMSI ?"
        ),
        (
            "📄",
            "Smart Document Analysis",
            "Ask questions about indexed institutional documents.",
            "Résume les informations principales des documents disponibles."
        ),
        (
            "🕸️",
            "Knowledge Discovery",
            "Discover relevant information across the university corpus.",
            "Quelles sont les principales thématiques présentes dans le corpus ?"
        ),
        (
            "🌍",
            "Multilingual Intelligence",
            "Explore the assistant's multilingual capabilities.",
            "Explique-moi les formations universitaires en français et en anglais."
        ),
        (
            "🎓",
            "Student Success",
            "Explore student services, academic guidance and study information.",
            "Quelles informations académiques sont disponibles pour les étudiants ?"
        ),
        (
            "💡",
            "Research Assistant",
            "Use the RAG engine to explore a research topic.",
            "Quels sujets de recherche peuvent être explorés à partir des documents disponibles ?"
        )
    ]

    for start in range(0, len(modules), 2):

        columns = st.columns(2)

        for column, module in zip(columns, modules[start:start + 2]):

            icon, title, description, prompt = module

            with column:
                render_card(icon, title, description)

                if st.button(
                    f"Explore {title} →",
                    key=f"innovation_{title}",
                    use_container_width=True
                ):
                    launch_assistant(prompt)


# =========================================================
# 11. DOCUMENT CENTER
# =========================================================

elif st.session_state.page == "Document Center":

    render_hero(
        "KNOWLEDGE BASE MANAGEMENT",
        'Your <span>Document Center.</span>',
        "Manage the documents used by UniMind AI to build its university knowledge base.",
        "📚"
    )

    render_section("Add new knowledge")

    uploaded_files = st.file_uploader(
        "Upload university documents",
        type=SUPPORTED_EXTENSIONS,
        accept_multiple_files=True
    )

    target_institution = st.selectbox(
        "Associate documents with",
        list(INSTITUTIONS.keys()),
        key="upload_institution"
    )

    if st.button("⚡ Save and index documents", use_container_width=True):

        if not uploaded_files:
            st.warning("Please upload at least one document.")

        else:

            destination = RAW_DIR / INSTITUTIONS[target_institution]
            destination.mkdir(parents=True, exist_ok=True)

            saved_paths = []

            for uploaded_file in uploaded_files:

                safe_name = Path(uploaded_file.name).name
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")

                destination_path = destination / f"{timestamp}_{safe_name}"

                with open(destination_path, "wb") as file:
                    file.write(uploaded_file.getbuffer())

                saved_paths.append(destination_path)

            pipeline = None

            try:
                # Close the cached RAG engine before opening
                # another local Qdrant client on the same storage.
                try:
                    cached_rag = get_rag_engine()
                    cached_rag.close()
                except Exception:
                    pass

                get_rag_engine.clear()

                from backend.ingestion.indexing_pipeline import IndexingPipeline

                pipeline = IndexingPipeline()

                for document_path in saved_paths:

                    with st.spinner(f"Indexing {document_path.name}..."):

                        result = pipeline.index_file(document_path)

                    st.success(
                        f"{document_path.name} : "
                        f"{result['indexed_points']} passages indexed."
                    )

                st.success("Document indexing completed.")

            except Exception as error:
                st.error(f"Indexing error: {error}")

            finally:
                if pipeline is not None:
                    pipeline.close()

                get_rag_engine.clear()

    st.markdown("---")

    render_section("Current document library")

    if RAW_DIR.exists():

        documents = [
            path for path in RAW_DIR.rglob("*")
            if path.is_file()
            and path.suffix.lower() in {
                ".pdf", ".docx", ".txt", ".html", ".htm"
            }
            and "test" not in [part.lower() for part in path.parts]
        ]

        st.metric("Local documents", len(documents))

        if documents:

            for document in sorted(documents):

                relative_path = document.relative_to(RAW_DIR)

                st.markdown(
                    f"""
                    <div class="source-card">
                        📄 <strong>{html.escape(document.name)}</strong><br>
                        <span class="small-muted">
                            {html.escape(str(relative_path))}
                        </span>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

        else:
            st.info("No documents found in the local corpus.")

    else:
        st.info("The raw document directory does not exist yet.")


# =========================================================
# 12. ANALYTICS
# =========================================================

elif st.session_state.page == "Analytics":

    render_hero(
        "CAMPUS KNOWLEDGE OBSERVATORY",
        'Explore your <span>Analytics.</span>',
        "Monitor the local document collection and understand the composition of your knowledge base.",
        "📊"
    )

    render_section("Corpus overview")

    institution_counts = {}
    extension_counts = {}

    if RAW_DIR.exists():

        documents = [
            path for path in RAW_DIR.rglob("*")
            if path.is_file()
            and path.suffix.lower() in {
                ".pdf", ".docx", ".txt", ".html", ".htm"
            }
            and "test" not in [part.lower() for part in path.parts]
        ]

        for document in documents:

            relative_parts = document.relative_to(RAW_DIR).parts

            if relative_parts:
                institution = relative_parts[0]
            else:
                institution = "Other"

            institution_counts[institution] = (
                institution_counts.get(institution, 0) + 1
            )

            extension = document.suffix.lower()
            extension_counts[extension] = (
                extension_counts.get(extension, 0) + 1
            )

    else:
        documents = []

    metric_columns = st.columns(3)

    with metric_columns[0]:
        st.markdown(f"""
        <div class="metric">
            <div class="metric-label">Local documents</div>
            <div class="metric-value">{len(documents)}</div>
        </div>
        """, unsafe_allow_html=True)

    with metric_columns[1]:
        st.markdown(f"""
        <div class="metric">
            <div class="metric-label">Institutions / folders</div>
            <div class="metric-value">{len(institution_counts)}</div>
        </div>
        """, unsafe_allow_html=True)

    with metric_columns[2]:
        st.markdown(f"""
        <div class="metric">
            <div class="metric-label">File formats</div>
            <div class="metric-value">{len(extension_counts)}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:

        st.markdown("#### Documents by institution")

        if institution_counts:
            st.bar_chart(institution_counts)
        else:
            st.info("No document data available.")

    with chart_col2:

        st.markdown("#### Documents by file format")

        if extension_counts:
            st.bar_chart(extension_counts)
        else:
            st.info("No file-format data available.")

    st.caption(
        "These indicators describe files stored locally. "
        "They do not represent indexed passage counts or model performance."
    )


# =========================================================
# 13. CAREER & PFE CENTER
# =========================================================

elif st.session_state.page == "Career & PFE":

    render_hero(
        "STUDENT FUTURE • CAREER INTELLIGENCE",
        'Build your <span>next chapter.</span>',
        "Explore internships, final-year projects, academic preparation and career guidance "
        "through the UniMind AI assistant.",
        "🎯"
    )

    render_section("Career intelligence modules")

    career_modules = [
        (
            "💼",
            "Internship opportunities",
            "Explore internship-related information in available documents.",
            "Quelles informations sont disponibles concernant les stages ?"
        ),
        (
            "🎓",
            "PFE preparation",
            "Explore final-year project requirements and academic procedures.",
            "Quelles sont les informations disponibles sur le PFE et sa préparation ?"
        ),
        (
            "🧪",
            "Research project ideas",
            "Discover research themes related to the indexed knowledge.",
            "Propose des pistes de recherche à partir des documents disponibles."
        ),
        (
            "📈",
            "Career development",
            "Explore skills, learning paths and professional preparation.",
            "Quelles compétences et parcours académiques sont mentionnés dans les documents ?"
        )
    ]

    for start in range(0, len(career_modules), 2):

        columns = st.columns(2)

        for column, module in zip(
            columns, career_modules[start:start + 2]
        ):

            icon, title, description, prompt = module

            with column:
                render_card(icon, title, description)

                if st.button(
                    f"Explore →",
                    key=f"career_{title}",
                    use_container_width=True
                ):
                    launch_assistant(prompt)


# =========================================================
# 14. FOOTER
# =========================================================

st.markdown("""
<div class="footer">
    <strong>UNIMIND AI</strong><br>
    INTELLIGENCE FOR THE CAMPUS OF TOMORROW<br>
    <span style="color:#52728B;">
        LOCAL AI • HYBRID RAG • MULTILINGUAL KNOWLEDGE
    </span>
</div>
""", unsafe_allow_html=True)
