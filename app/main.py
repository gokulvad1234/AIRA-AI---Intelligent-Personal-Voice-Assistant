import streamlit as st

from app.assistant import (
    get_ai_response,
    update_conversation_summary
)
from app.speech import speech_to_text, text_to_speech
from app.database import (
    init_db,
    create_chat,
    save_message,
    get_all_chats,
    get_chat_messages,
    update_chat_title,
    delete_chat,
    clear_all_chats,
)

# =====================================================
# PAGE CONFIG
# =====================================================

st.set_page_config(
    page_title="AIRA AI",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded",
)

init_db()

# =====================================================
# SESSION STATE
# =====================================================

defaults = {
    "chat_id": None,
    "messages": [],
    "rename_chat_id": None,
    "confirm_delete_all": False,
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# =====================================================
# CUSTOM DESIGN
# =====================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
    --bg: #0b1020;
    --sidebar: #10182b;
    --card: #141e33;
    --border: #293750;
    --accent: #8978ff;
    --text: #edf2ff;
    --muted: #91a0b9;
}

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: var(--bg);
    color: var(--text);
}

/* SIDEBAR */

[data-testid="stSidebar"] {
    background: var(--sidebar);
    border-right: 1px solid var(--border);
}

[data-testid="stSidebar"] > div:first-child {
    padding: 25px 17px;
}

.brand {
    font-size: 32px;
    font-weight: 800;
    color: white;
    letter-spacing: -1.5px;
}

.brand span {
    color: var(--accent);
}

.brand-caption {
    font-size: 10px;
    color: var(--muted);
    letter-spacing: 2px;
    margin-top: 3px;
    margin-bottom: 30px;
}

.sidebar-heading {
    font-size: 10px;
    color: #8290aa;
    font-weight: 700;
    letter-spacing: 1.5px;
    margin: 25px 0 12px;
}

/* HEADER */

.top-title {
    font-size: 23px;
    font-weight: 800;
    color: white;
}

.top-subtitle {
    font-size: 12px;
    color: var(--muted);
}

/* HERO */

.hero {
    text-align: center;
    padding: 65px 10px 48px;
}

.hero-icon {
    width: 78px;
    height: 78px;
    margin: auto;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 24px;
    background: linear-gradient(135deg, #8978ff, #329cff);
    box-shadow: 0 0 50px #8978ff35;
    font-size: 36px;
    color: white;
}

.hero h1 {
    font-size: 39px;
    font-weight: 800;
    color: white;
    letter-spacing: -1.5px;
    margin-top: 24px;
    margin-bottom: 10px;
}

.hero p {
    font-size: 14px;
    color: var(--muted);
    line-height: 1.7;
}

/* FEATURE SECTION */

.explore-title {
    color: white;
    font-size: 17px;
    font-weight: 700;
    margin-top: 20px;
    margin-bottom: 20px;
}

.feature-card {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 22px;
    min-height: 155px;
}

.feature-icon {
    font-size: 25px;
    margin-bottom: 12px;
}

.feature-card h4 {
    color: white;
    font-size: 15px;
    font-weight: 700;
    margin-bottom: 8px;
}

.feature-card p {
    color: var(--muted);
    font-size: 12px;
    line-height: 1.7;
}

/* CHAT MESSAGES */

[data-testid="stChatMessage"] {
    background: #131d32;
    border: 1px solid #263650;
    border-radius: 16px;
    padding: 16px;
    margin-bottom: 15px;
}

/* CHAT INPUT */

[data-testid="stChatInput"] {
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    margin-top: 25px !important;
}

[data-testid="stChatInput"] > div {
    background: #141e33 !important;
    border: 1px solid #344362 !important;
    border-radius: 16px !important;
    box-shadow: none !important;
}

[data-testid="stChatInput"] textarea {
    background: transparent !important;
    color: white !important;
    border: none !important;
    box-shadow: none !important;
}

[data-testid="stChatInput"] > div:focus-within {
    border: 1px solid var(--accent) !important;
    box-shadow: none !important;
}

[data-testid="stChatInput"] textarea::placeholder {
    color: #8290aa !important;
}

/* BUTTONS */

.stButton > button {
    background: #18243b;
    color: white;
    border: 1px solid #344362;
    border-radius: 10px;
    min-height: 40px;
    transition: 0.2s ease;
}

.stButton > button:hover {
    background: #222f4c;
    border-color: var(--accent);
    color: white;
}

/* VOICE INPUT */

[data-testid="stAudioInput"] {
    background: #141e33;
    border: 1px solid var(--border);
    border-radius: 15px;
    padding: 18px;
}

/* FOOTER */

.footer {
    text-align: center;
    color: #71809a;
    font-size: 11px;
    padding: 35px 0 15px;
}

hr {
    border-color: var(--border);
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# CHAT MANAGEMENT
# =====================================================

def start_new_chat():
    chat_id = create_chat("New Conversation")
    st.session_state.chat_id = chat_id
    st.session_state.messages = []
    st.session_state.rename_chat_id = None


def load_chat(chat_id):
    st.session_state.chat_id = chat_id
    st.session_state.messages = get_chat_messages(chat_id)
    st.session_state.rename_chat_id = None


def process_message(prompt):

    if not prompt or not prompt.strip():
        return

    if st.session_state.chat_id is None:
        start_new_chat()

    chat_id = st.session_state.chat_id
    previous_messages = st.session_state.messages.copy()

    save_message(chat_id, "user", prompt)

    if not previous_messages:
        title = prompt.strip()[:35]

        if len(prompt.strip()) > 35:
            title += "..."

        update_chat_title(chat_id, title)

    with st.spinner("AIRA is thinking..."):

        response = get_ai_response(
            prompt,
            previous_messages
        )

    save_message(chat_id, "assistant", response)

    st.session_state.messages = get_chat_messages(chat_id)

    # Automatically update long-term conversation summary
    update_conversation_summary(
        chat_id,
        st.session_state.messages
    )


def remove_chat(chat_id):

    delete_chat(chat_id)

    if st.session_state.chat_id == chat_id:
        st.session_state.chat_id = None
        st.session_state.messages = []


# =====================================================
# SIDEBAR
# =====================================================

with st.sidebar:

    st.markdown("""
    <div class="brand">✦ AIRA<span>.</span></div>
    <div class="brand-caption">YOUR PERSONAL AI ASSISTANT</div>
    """, unsafe_allow_html=True)

    if st.button(
        "＋  New Conversation",
        key="new_conversation",
        use_container_width=True
    ):
        start_new_chat()
        st.rerun()

    st.markdown(
        '<div class="sidebar-heading">CHAT HISTORY</div>',
        unsafe_allow_html=True
    )

    chats = get_all_chats()

    if not chats:
        st.caption("No conversations yet.")

    for chat in chats:

        chat_id = chat["id"]

        if st.session_state.rename_chat_id == chat_id:

            new_title = st.text_input(
                "Rename conversation",
                value=chat["title"],
                key=f"rename_input_{chat_id}"
            )

            if st.button("Save", key=f"save_{chat_id}"):
                if new_title.strip():
                    update_chat_title(chat_id, new_title.strip())

                st.session_state.rename_chat_id = None
                st.rerun()

        else:

            col1, col2, col3 = st.columns(
                [5, 1, 1],
                vertical_alignment="center"
            )

            with col1:

                if st.button(
                    f"💬 {chat['title'][:20]}",
                    key=f"open_{chat_id}",
                    use_container_width=True
                ):
                    load_chat(chat_id)
                    st.rerun()

            with col2:

                if st.button(
                    "",
                    key=f"edit_{chat_id}",
                    icon=":material/edit:",
                    help="Rename"
                ):
                    st.session_state.rename_chat_id = chat_id
                    st.rerun()

            with col3:

                if st.button(
                    "",
                    key=f"delete_{chat_id}",
                    icon=":material/delete:",
                    help="Delete conversation"
                ):
                    remove_chat(chat_id)
                    st.rerun()

    st.markdown("---")

    if st.button(
        "Clear All History",
        key="clear_history",
        use_container_width=True
    ):
        st.session_state.confirm_delete_all = True

    if st.session_state.confirm_delete_all:

        st.warning("Delete all conversations?")

        yes, no = st.columns(2)

        with yes:
            if st.button("Confirm", key="confirm_delete_all_btn"):
                clear_all_chats()
                st.session_state.chat_id = None
                st.session_state.messages = []
                st.session_state.confirm_delete_all = False
                st.rerun()

        with no:
            if st.button("Cancel", key="cancel_delete_all_btn"):
                st.session_state.confirm_delete_all = False
                st.rerun()

    st.markdown("---")
    st.caption("✦ Powered by Google Gemini")
    st.caption("AIRA AI · Personal Assistant")


# =====================================================
# MAIN HEADER
# =====================================================

left, right = st.columns([5, 1])

with left:

    st.markdown(
        '<div class="top-title">✦ AIRA AI</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="top-subtitle">Intelligent conversations. Natural interactions.</div>',
        unsafe_allow_html=True
    )

with right:

    st.markdown(
        '<div style="text-align:right;color:#63d9a4;padding-top:12px;">● Online</div>',
        unsafe_allow_html=True
    )

st.markdown("---")


# =====================================================
# CHAT TAB
# =====================================================

chat_tab, voice_tab = st.tabs([
    "💬 Chat Assistant",
    "🎙️ Voice Assistant"
])


with chat_tab:

    if not st.session_state.messages:

        # Welcome section

        st.markdown("""
        <div class="hero">
            <div class="hero-icon">✦</div>
            <h1>What can I help you with?</h1>
            <p>
                I'm AIRA, your personal AI assistant.
                Ask questions, explore ideas and get things done.
            </p>
        </div>
        """, unsafe_allow_html=True)

        # Explore section

        st.markdown(
            '<div class="explore-title">Explore AIRA</div>',
            unsafe_allow_html=True
        )

        c1, c2, c3 = st.columns(3)

        with c1:
            st.markdown("""
            <div class="feature-card">
                <div class="feature-icon">✧</div>
                <h4>Learn Anything</h4>
                <p>
                    Understand technology, science and complex
                    topics through simple explanations.
                </p>
            </div>
            """, unsafe_allow_html=True)

        with c2:
            st.markdown("""
            <div class="feature-card">
                <div class="feature-icon">⌘</div>
                <h4>Write & Create</h4>
                <p>
                    Generate ideas, write content, debug code
                    and improve productivity.
                </p>
            </div>
            """, unsafe_allow_html=True)

        with c3:
            st.markdown("""
            <div class="feature-card">
                <div class="feature-icon">◈</div>
                <h4>Think & Solve</h4>
                <p>
                    Analyze problems and get practical
                    step-by-step guidance.
                </p>
            </div>
            """, unsafe_allow_html=True)

        # Extra spacing before chat input
        st.markdown(
            '<div style="height:45px;"></div>',
            unsafe_allow_html=True
        )

    # Existing conversation

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Input box

    prompt = st.chat_input("Message AIRA...")

    if prompt:
        process_message(prompt)
        st.rerun()


# =====================================================
# VOICE ASSISTANT
# =====================================================

with voice_tab:

    st.markdown("""
    <div class="hero">
        <div class="hero-icon">🎙️</div>
        <h1>Talk to AIRA</h1>
        <p>
            Speak naturally. AIRA will listen,
            understand and respond to you.
        </p>
    </div>
    """, unsafe_allow_html=True)

    audio_data = st.audio_input("Record your voice message")

    if audio_data:

        if st.button(
            "Process Voice Message",
            use_container_width=True
        ):

            with st.spinner("AIRA is listening..."):

                recognized_text = speech_to_text(
                    audio_data.getvalue()
                )

            st.markdown("#### Your Message")
            st.info(recognized_text)

            if (
                recognized_text
                and not recognized_text.startswith("Sorry")
                and not recognized_text.startswith("Audio processing error")
            ):

                process_message(recognized_text)

                st.success("AIRA response generated!")

                last_message = st.session_state.messages[-1]

                st.markdown("#### AIRA's Response")

                with st.container(border=True):
                    st.markdown(last_message["content"])

                try:

                    audio_response = text_to_speech(
                        last_message["content"]
                    )

                    st.markdown("#### Listen to AIRA")

                    st.audio(
                        audio_response,
                        format="audio/wav"
                    )

                except Exception as error:

                    st.warning(
                        f"Voice output unavailable: {error}"
                    )


# =====================================================
# FOOTER
# =====================================================

st.markdown("""
<div class="footer">
    ✦ AIRA AI &nbsp; | &nbsp;
    Built with Streamlit and Google Gemini
</div>
""", unsafe_allow_html=True)