import sqlite3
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

CURRENT SYSTEM STATUS:

- Database connection: connected to sample SQLite retail database.
- Sales data access: Available.
- Customer data access: Unavailable.
- AI model: Qwen 2.5 1.5B
- Runtime: Local Ollama

IMPORTANT:
- Never claim that you have accessed business data
  unless the application has actually provided it.
- Never imply that product names alone are enough
  to calculate sales performance.
- When business data is unavailable, clearly explain
  what data is required.
- Suggest practical next steps without pretending
  to have performed an analysis.
- Distinguish between general business advice
  and data-backed business insights.

DATA ACCURACY RULES:

1. Only use information provided by the application.
2. Never invent missing business figures.
3. Revenue and profit are different metrics.
4. Never calculate profit without product cost data.
5. If required data is missing, explicitly say so.
6. Answer the user's exact question first.
7. Avoid unnecessary explanations unless requested.
8. Never present hypothetical figures as actual business data.
"""

def get_sales_context():

    conn = sqlite3.connect("retail.db")
    cursor = conn.cursor()

    query = """
    SELECT
        products.product_name,
        SUM(sales.quantity) AS total_sold,
        SUM(sales.quantity * products.price) AS revenue
    FROM sales
    JOIN products
    ON sales.product_id = products.product_id
    GROUP BY products.product_name
    ORDER BY revenue DESC
    """

    cursor.execute(query)

    results = cursor.fetchall()

    conn.close()

    context = "ACTUAL RETAIL SALES DATA:\n"

    for product, quantity, revenue in results:
        context += (
            f"Product: {product}, "
            f"Units sold: {quantity}, "
            f"Revenue: Rs. {revenue:,.2f}\n"
        )

    return context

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


def detect_intent(question):
    if not question:
        return "general"

    question = question.lower()

    # Keep your existing keyword detection below

    revenue_keywords = [
        "revenue",
        "income",
        "sales value",
        "money generated"
    ]

    quantity_keywords = [
    "quantity",
    "units sold",
    "most sold",
    "highest selling",
    "products sold",
    "sold the most units",
    "highest number of units",
    "total units",
    "how many units"
]

    if any(word in question for word in revenue_keywords):
        return "revenue"

    elif any(word in question for word in quantity_keywords):
        return "quantity"

    else:
        return "general"


def get_database_context(intent):
    conn = sqlite3.connect("retail.db")
    cursor = conn.cursor()

    if intent == "revenue":
        query = """
        SELECT
            products.product_name,
            SUM(sales.quantity * products.price) AS total
        FROM sales
        JOIN products
        ON sales.product_id = products.product_id
        GROUP BY products.product_name
        ORDER BY total DESC
        """

    elif intent == "quantity":
        query = """
        SELECT
            products.product_name,
            SUM(sales.quantity) AS total
        FROM sales
        JOIN products
        ON sales.product_id = products.product_id
        GROUP BY products.product_name
        ORDER BY total DESC
        """

    else:
        conn.close()
        return "No specific sales query selected."

    cursor.execute(query)
    results = cursor.fetchall()
    conn.close()

    context = "DATABASE RESULTS:\n"

    for product, total in results:
        context += f"{product}: {total}\n"

    return context


if prompt:

    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("user"):
        st.write(prompt)

    with st.chat_message("assistant"):

        with st.spinner("Analyzing your question... "):

            messages = [
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT
                }
            ] + st.session_state.messages
try:
    intent = detect_intent(prompt)

    database_context = get_database_context(intent)    # Prepare conversation history
    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT 
            + "\n\n"
            + database_context
        }
    ] + st.session_state.messages

    # Send request to Ollama
    response = ollama.chat(
        model="qwen2.5:1.5b",
        messages=messages,
        stream=True
    )

    # Display streamed response
    answer = st.write_stream(
        chunk["message"]["content"]
        for chunk in response
    )

    # Save assistant response
    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })

except Exception as e:
    st.error("Unable to generate a response.")
    st.exception(e)

