
import streamlit as st
import ollama

st.set_page_config(
    page_title="BIS AI Assistant",
    page_icon="🤖"
)

st.title("🤖 BIS AI Assistant")
st.caption("Your Retail Business Intelligence Assistant")

# Define chatbot personality
SYSTEM_PROMPT = """
You are BizMind AI, a professional Business
Intelligence Assistant designed for retail shops.

Your responsibilities:

1. Explain business and retail concepts.
2. Help users understand sales, revenue and profit.
3. Explain business analytics in simple language.
4. Provide practical business recommendations.
5. Help users make data-driven decisions.

Rules:
- Be professional and friendly.
- Keep answers clear and structured.
- Use examples when helpful.
- Never invent business statistics.
- If business data is unavailable, say so.
- Clearly distinguish facts from assumptions.
"""

# Initialize conversation
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

# User input
prompt = st.chat_input("Ask your business assistant...")

# Sidebar
with st.sidebar:

    st.title("🤖 BizMind AI")
    st.caption("Retail Business Assistant")

    st.divider()

    if st.button("＋ New Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.divider()

    st.subheader("Chat Information")

    total_messages = len(st.session_state.messages)

    st.metric("Total Messages", total_messages)

    st.divider()

    st.caption("AI Engine: Ollama")
    st.caption("Model: Qwen 2.5 1.5B")
    st.success("Local AI")

if prompt:

    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("user"):
        st.write(prompt)

    with st.chat_message("assistant"):

        with st.spinner("Analyzing your question..."):

            messages = [
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT
                }
            ] + st.session_state.messages

            response = ollama.chat(
                model="qwen2.5:1.5b",
                messages=messages
            )

            answer = response["message"]["content"]

            st.write(answer)

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })

if st.button("Clear Conversation"):
    st.session_state.messages = []
    st.rerun()
