import os
import time
import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI

# ---------------------------
# Load Environment Variables
# ---------------------------
load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "").strip()
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()

OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL", "").strip() or "openai/gpt-4o-mini"
GROQ_MODEL = os.getenv("GROQ_MODEL", "").strip() or "llama-3.1-70b-versatile"

DEFAULT_PROVIDER = os.getenv("LLM_PROVIDER", "openrouter").strip().lower()

# ---------------------------
# Streamlit Page Config
# ---------------------------
st.set_page_config(page_title="AI Chatbot", layout="wide")

# ---------------------------
# Build API Client
# ---------------------------
def build_client(provider: str) -> OpenAI:

    if provider == "openrouter":
        return OpenAI(
            api_key=OPENROUTER_API_KEY,
            base_url="https://openrouter.ai/api/v1",
            default_headers={
                "HTTP-Referer": "http://localhost:8501",
                "X-Title": "AI Chatbot"
            }
        )

    if provider == "groq":
        return OpenAI(
            api_key=GROQ_API_KEY,
            base_url="https://api.groq.com/openai/v1"
        )

    raise ValueError("Unknown provider")

# ---------------------------
# UI Styling (Your Background Image)
# ---------------------------
st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap');

html, body, .stApp{
    background:url("https://sl.bing.net/jBGsmNbMKVo");
    background-size:cover;
    background-position:center;
    background-attachment:fixed;
    font-family:'Inter', sans-serif;
    color:white;
}

/* Dark overlay for readability */

.stApp::before{
    content:"";
    position:fixed;
    top:0;
    left:0;
    width:100%;
    height:100%;
    background:rgba(0,0,0,0.6);
    z-index:-1;
}

#MainMenu, footer, header{
    visibility:hidden;
}

.app-container{
    max-width:900px;
    margin:auto;
    padding:20px;
}

.title{
    font-size:30px;
    font-weight:600;
}

.subtitle{
    font-size:14px;
    opacity:0.85;
    margin-bottom:20px;
}

.chat-container{
    display:flex;
    flex-direction:column;
    gap:12px;
    padding:16px;
    background:rgba(17,24,39,0.85);
    backdrop-filter:blur(10px);
    border-radius:16px;
}

.msg{
    padding:12px 16px;
    border-radius:14px;
    max-width:70%;
    font-size:15px;
}

.user-msg{
    background:#2563eb;
    align-self:flex-end;
}

.assistant-msg{
    background:#1f2937;
    align-self:flex-start;
}

textarea{
    background:#111827 !important;
    color:white !important;
}

div[data-testid="stChatInput"] textarea{
    border-radius:12px !important;
}

/* Mobile Responsive */

@media (max-width:768px){

.app-container{
    padding:10px;
}

.title{
    font-size:22px;
}

.msg{
    max-width:90%;
    font-size:14px;
}

}

</style>
""", unsafe_allow_html=True)

# ---------------------------
# Header
# ---------------------------
st.markdown("""
<div class="app-container">
<div class="title">☁ AI Chatbot</div>
<div class="subtitle">Multi Provider AI (OpenRouter + Groq)</div>
""", unsafe_allow_html=True)

# ---------------------------
# Provider Selection
# ---------------------------
available_providers = []

if OPENROUTER_API_KEY:
    available_providers.append("openrouter")

if GROQ_API_KEY:
    available_providers.append("groq")

if not available_providers:
    st.error("Missing API keys in .env file")
    st.stop()

default_provider = DEFAULT_PROVIDER if DEFAULT_PROVIDER in available_providers else available_providers[0]

provider = default_provider

if len(available_providers) > 1:
    provider = st.sidebar.selectbox(
        "Provider",
        available_providers,
        index=available_providers.index(default_provider)
    )

model_name = OPENROUTER_MODEL if provider == "openrouter" else GROQ_MODEL

# ---------------------------
# Chat Memory
# ---------------------------
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role":"assistant","content":"Hi 👋 How can I help you today?"}
    ]

# ---------------------------
# Display Chat
# ---------------------------
st.markdown('<div class="chat-container">', unsafe_allow_html=True)

for msg in st.session_state.messages:

    if msg["role"] == "user":
        st.markdown(
            f'<div class="msg user-msg">{msg["content"]}</div>',
            unsafe_allow_html=True
        )

    else:
        st.markdown(
            f'<div class="msg assistant-msg">{msg["content"]}</div>',
            unsafe_allow_html=True
        )

st.markdown("</div>", unsafe_allow_html=True)

# ---------------------------
# Chat Input
# ---------------------------
if prompt := st.chat_input(f"Message {provider}..."):

    try:
        client = build_client(provider)

        history = []

        for m in st.session_state.messages[-6:]:
            history.append({"role":m["role"],"content":m["content"]})

        response = client.chat.completions.create(
            model=model_name,
            messages=history + [{"role":"user","content":prompt}],
            temperature=0.7
        )

        response_text = response.choices[0].message.content

    except Exception as e:
        response_text = f"Error: {str(e)}"

    st.session_state.messages.append({"role":"user","content":prompt})
    st.session_state.messages.append({"role":"assistant","content":response_text})

    st.rerun()
