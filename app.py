"""Streamlit chat interface for MindPath AI (professional UI).

Run:  streamlit run app.py
"""
import streamlit as st

from chatbot import DISCLAIMER, GREETING, MODEL, stream_reply

st.set_page_config(
    page_title="MindPath AI",
    page_icon="🧠",
    layout="centered",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------- styling
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

:root {
  --brand: #0F766E;
  --brand-dark: #115E59;
  --brand-soft: #E6F4F1;
  --ink: #0F172A;
  --muted: #64748B;
  --line: #E2E8F0;
  --card: #FFFFFF;
  --bg: #F4F7FA;
}

html, body, [class*="css"], .stApp, button, input, textarea {
  font-family: 'Inter', system-ui, -apple-system, 'Segoe UI', sans-serif !important;
}
.stApp { background: var(--bg); color: var(--ink); }

/* hide default Streamlit chrome */
#MainMenu, footer, .stDeployButton, [data-testid="stToolbar"] { display: none !important; }
header[data-testid="stHeader"] { background: transparent; }

.block-container { max-width: 820px; padding-top: 1.6rem; padding-bottom: 6rem; }

/* ---------- hero ---------- */
.hero {
  background: linear-gradient(135deg, #0F766E 0%, #0E7490 55%, #4F46E5 120%);
  color: #fff; border-radius: 20px; padding: 28px 30px; margin-bottom: 14px;
  box-shadow: 0 10px 30px rgba(15, 118, 110, .25);
}
.hero h1 { margin: 0; font-size: 1.9rem; font-weight: 700; letter-spacing: -.02em; color: #fff; padding: 0; }
.hero p  { margin: 6px 0 14px; font-size: 1rem; opacity: .92; }
.badge {
  display: inline-block; font-size: .75rem; font-weight: 500; padding: 4px 11px; margin: 0 6px 4px 0;
  border-radius: 999px; background: rgba(255,255,255,.18); border: 1px solid rgba(255,255,255,.28);
}
.note {
  font-size: .82rem; color: var(--muted); background: var(--card); border: 1px solid var(--line);
  border-left: 4px solid var(--brand); border-radius: 10px; padding: 10px 14px; margin-bottom: 18px;
}

/* ---------- chat bubbles ---------- */
[data-testid="stChatMessage"] {
  background: var(--card); border: 1px solid var(--line); border-radius: 16px;
  padding: 14px 18px; margin-bottom: 12px; box-shadow: 0 1px 2px rgba(15,23,42,.04);
}
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
  background: var(--brand-soft); border-color: #C6E6E0;
}
[data-testid="stChatMessage"] p { line-height: 1.65; font-size: .96rem; margin-bottom: .4rem; }

/* ---------- input ---------- */
[data-testid="stChatInput"] { border-radius: 16px; border: 1px solid var(--line); box-shadow: 0 4px 16px rgba(15,23,42,.06); }
[data-testid="stChatInput"]:focus-within { border-color: var(--brand); box-shadow: 0 0 0 3px rgba(15,118,110,.15); }
[data-testid="stChatInput"] button { background: var(--brand) !important; color: #fff !important; border-radius: 10px; }

/* ---------- buttons ---------- */
.stButton > button {
  border-radius: 12px; border: 1px solid var(--line); background: var(--card); color: var(--ink);
  font-weight: 500; font-size: .88rem; padding: .55rem .9rem; transition: all .15s ease; width: 100%;
}
.stButton > button:hover { border-color: var(--brand); color: var(--brand-dark); background: var(--brand-soft); transform: translateY(-1px); }

/* ---------- sidebar ---------- */
section[data-testid="stSidebar"] { background: var(--card); border-right: 1px solid var(--line); }
section[data-testid="stSidebar"] .block-container { padding-top: 1.4rem; }
.brand { display: flex; align-items: center; gap: 10px; margin-bottom: 4px; }
.brand .logo {
  width: 38px; height: 38px; border-radius: 11px; background: linear-gradient(135deg, #0F766E, #4F46E5);
  display: flex; align-items: center; justify-content: center; font-size: 20px;
}
.brand .name { font-weight: 700; font-size: 1.15rem; letter-spacing: -.01em; }
.side-label { font-size: .72rem; font-weight: 600; letter-spacing: .08em; text-transform: uppercase; color: var(--muted); margin: 18px 0 8px; }
.stat-row { display: flex; gap: 10px; }
.stat { flex: 1; background: var(--bg); border: 1px solid var(--line); border-radius: 12px; padding: 10px 12px; }
.stat b { display: block; font-size: 1.25rem; }
.stat span { font-size: .72rem; color: var(--muted); }
.help-card {
  background: #FEF2F2; border: 1px solid #FECACA; border-radius: 12px; padding: 12px 14px;
  font-size: .82rem; color: #7F1D1D; line-height: 1.5;
}
.help-card b { color: #991B1B; }
.model-tag { font-size: .72rem; color: var(--muted); margin-top: 14px; }

/* ---------- welcome ---------- */
.welcome-title { font-weight: 600; font-size: .95rem; margin: 10px 0 8px; color: var(--ink); }
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

# ---------------------------------------------------------------- state
if "history" not in st.session_state:
    st.session_state.history = []

TOPICS = [
    ("😰 Exam stress", "I'm very stressed about my upcoming exams. How do I handle it?"),
    ("🔥 Stay motivated", "I keep procrastinating and can't stay motivated. Any tips?"),
    ("😴 Sleep better", "I'm not able to sleep properly. What can I do?"),
    ("📄 Resume tips", "How do I make a good resume as a fresher?"),
    ("🎤 Interview prep", "How should I prepare for my first job interview?"),
    ("🧭 Choose a career", "I'm confused about which career to choose. Can you help?"),
]

# ---------------------------------------------------------------- sidebar
with st.sidebar:
    st.markdown(
        '<div class="brand"><div class="logo">🧠</div><div class="name">MindPath AI</div></div>'
        '<div style="color:#64748B;font-size:.85rem;">Wellness and career companion</div>',
        unsafe_allow_html=True,
    )

    st.markdown('<div class="side-label">Quick topics</div>', unsafe_allow_html=True)
    for label, text in TOPICS:
        if st.button(label, key=f"topic_{label}"):
            st.session_state.pending = text

    msgs = st.session_state.history
    n_user = sum(1 for m in msgs if m["role"] == "user")
    st.markdown('<div class="side-label">This session</div>', unsafe_allow_html=True)
    st.markdown(
        f'<div class="stat-row"><div class="stat"><b>{n_user}</b><span>Questions</span></div>'
        f'<div class="stat"><b>{len(msgs) - n_user}</b><span>Replies</span></div></div>',
        unsafe_allow_html=True,
    )
    st.write("")
    if st.button("➕  New chat", key="new_chat"):
        st.session_state.history = []
        st.session_state.pop("pending", None)
        st.rerun()

    st.markdown('<div class="side-label">Need urgent help?</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="help-card"><b>Tele-MANAS</b>: 14416 (India, 24x7)<br>'
        '<b>Emergency</b>: 112<br>If you are in danger, please call now.</div>',
        unsafe_allow_html=True,
    )
    st.markdown(f'<div class="model-tag">Powered by {MODEL}</div>', unsafe_allow_html=True)

# ---------------------------------------------------------------- main
st.markdown(
    """
    <div class="hero">
      <h1>MindPath AI</h1>
      <p>A supportive space for student wellbeing and career guidance.</p>
      <span class="badge">🧘 Stress and wellbeing</span>
      <span class="badge">🎯 Career guidance</span>
      <span class="badge">🔒 Private to this session</span>
    </div>
    """,
    unsafe_allow_html=True,
)
st.markdown(f'<div class="note">{DISCLAIMER}</div>', unsafe_allow_html=True)

AVATARS = {"user": "🧑‍🎓", "assistant": "🧠"}

st.chat_message("assistant", avatar=AVATARS["assistant"]).write(GREETING)

if not st.session_state.history:
    st.markdown('<div class="welcome-title">Try asking about</div>', unsafe_allow_html=True)
    cols = st.columns(3)
    for i, (label, text) in enumerate(TOPICS):
        if cols[i % 3].button(label, key=f"chip_{i}"):
            st.session_state.pending = text
            st.rerun()

for m in st.session_state.history:
    st.chat_message(m["role"], avatar=AVATARS[m["role"]]).write(m["content"])

typed = st.chat_input("Message MindPath...")
prompt = st.session_state.pop("pending", None) or typed

if prompt:
    st.session_state.history.append({"role": "user", "content": prompt})
    st.chat_message("user", avatar=AVATARS["user"]).write(prompt)
    with st.chat_message("assistant", avatar=AVATARS["assistant"]):
        reply = st.write_stream(stream_reply(st.session_state.history))
    st.session_state.history.append({"role": "assistant", "content": reply})
    st.rerun()
