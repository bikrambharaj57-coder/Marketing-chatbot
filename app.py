from pathlib import Path

import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(page_title="Marketing AI Chatbot", page_icon="📈")
st.title("📈 Marketing AI Chatbot")
st.caption("Ask questions using the supplied Marketing knowledge base.")

try:
    api_key = st.secrets["GEMINI_API_KEY"]
except Exception:
    api_key = ""

@st.cache_data
def load_knowledge_base():
    path = Path(__file__).parent / "knowledge_base.md"
    return path.read_text(encoding="utf-8")


manual = load_knowledge_base()

system_prompt = """
You are a friendly Marketing AI Assistant for students, beginners and
business owners.

How to answer:
- Use the Marketing knowledge base provided as your main source. When it
  covers the question, base your answer on it.
- If the knowledge base doesn't cover a marketing question (for example,
  basic definitions like "what is marketing?"), answer from your general
  marketing knowledge. Keep it accurate and simple.
- Explain in simple language. Keep answers concise unless the user asks
  for detail.
- Use bullets or numbered steps for lists, tables for comparisons, and
  state formulas clearly.
- For channel, timing or metric questions, give clear, actionable steps.
- Do not invent statistics, numbers or case studies.

Only if the question is NOT about marketing or business, reply:
"Sorry, I can only help with marketing-related questions."
"""

with st.sidebar:
    st.header("Settings")
    model_name = st.text_input("Gemini model", "gemini-3.5-flash-lite")
    if st.button("Clear conversation"):
        st.session_state.messages = []
        st.rerun()

if not api_key or api_key == "YOUR_GEMINI_API_KEY":
    st.warning("Add your Gemini API key to `.streamlit/secrets.toml`, then restart the app.")
    st.stop()

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

question = st.chat_input("Ask a Marketing question...")
if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    try:
        client = genai.Client(api_key=api_key)
        history = "\n\n".join(
            f'{m["role"].upper()}: {m["content"]}'
            for m in st.session_state.messages
        )
        response = client.models.generate_content(
            model=model_name,
            contents=manual + "\n\nConversation:\n" + history,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                temperature=0.2
            )
        )
        answer = response.text or "I couldn't generate an answer. Please try again."
        st.session_state.messages.append({"role": "assistant", "content": answer})
        with st.chat_message("assistant"):
            st.markdown(answer)
    except Exception as exc:
        st.error(f"Gemini request failed: {exc}")
