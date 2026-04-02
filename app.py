import os
import streamlit as st
import sqlite3
from typing import TypedDict
from openai import OpenAI
from langgraph.graph import StateGraph

# 🔐 SET YOUR API KEY


client = OpenAI()

# ---------------- DATABASE ----------------
conn = sqlite3.connect("app.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS tickets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    issue TEXT,
    status TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS reviews (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    rating INTEGER,
    review TEXT,
    response TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    input TEXT,
    classification TEXT,
    ticket_id INTEGER,
    response TEXT,
    status TEXT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
)
""")

conn.commit()

# ---------------- LOG FUNCTION ----------------
def log_event(input_text, classification, ticket_id, response, status):
    cursor.execute(
        "INSERT INTO logs (input, classification, ticket_id, response, status) VALUES (?, ?, ?, ?, ?)",
        (input_text, classification, ticket_id, response, status)
    )
    conn.commit()

# ---------------- STATE ----------------
class State(TypedDict):
    input: str
    classification: str
    ticket_id: int
    response: str

# ---------------- CLASSIFIER ----------------
def classify_node(state: State):
    prompt = f"""
    Classify into:
    - positive_feedback
    - negative_feedback
    - query

    Message: {state['input']}
    Answer only one word.
    """

    res = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[{"role": "user", "content": prompt}]
    )

    state["classification"] = res.choices[0].message.content.strip().lower()
    return state

# ---------------- FEEDBACK ----------------
def feedback_node(state: State):
    if "negative" in state["classification"]:
        cursor.execute(
            "INSERT INTO tickets (issue, status) VALUES (?, ?)",
            (state["input"], "Pending")
        )
        conn.commit()
        state["ticket_id"] = cursor.lastrowid
    else:
        state["ticket_id"] = None

    return state

# ---------------- RESPONSE ----------------
def response_node(state: State):

    if state["classification"] == "positive_feedback":
        prompt = f"Write a warm thank you message for this feedback:\n{state['input']}"
        res = client.chat.completions.create(
            model="gpt-4.1-mini",
            messages=[{"role": "user", "content": prompt}]
        )
        state["response"] = res.choices[0].message.content.strip()
        status = "success"

    elif state["classification"] == "negative_feedback":
        state["response"] = f"""
⚠️ We sincerely apologize for the inconvenience.

Our team will look into your issue.

📄 Ticket ID: {state['ticket_id']}
"""
        status = "success"

    else:
        state["response"] = "📄 Please provide a valid ticket number."
        status = "failure"

    return state

# ---------------- QUERY ----------------
def query_node(state: State):
    import re
    match = re.search(r'\d+', state["input"])

    if not match:
        state["response"] = "Please provide a valid ticket number."
        return state

    ticket_id = int(match.group())

    cursor.execute("SELECT status FROM tickets WHERE id=?", (ticket_id,))
    result = cursor.fetchone()

    if result:
        state["response"] = f"📄 Ticket {ticket_id} status: {result[0]}"
    else:
        state["response"] = "Ticket not found."

    return state

# ---------------- ROUTING ----------------
def route(state: State):
    if state["classification"] in ["positive_feedback", "negative_feedback"]:
        return "feedback"
    return "query"

# ---------------- GRAPH ----------------
builder = StateGraph(State)

builder.add_node("classifier", classify_node)
builder.add_node("feedback", feedback_node)
builder.add_node("response", response_node)
builder.add_node("query", query_node)

builder.add_conditional_edges("classifier", route)
builder.add_edge("feedback", "response")
builder.add_edge("query", "response")

builder.set_entry_point("classifier")

graph = builder.compile()

# ---------------- UI ----------------
st.title("🏦 Banking Customer Support AI")

# -------- FORM --------
with st.form("review_form", clear_on_submit=True):
    rating = st.slider("Rate our service (1 = Bad, 5 = Excellent)", 1, 5)
    review = st.text_area("Write your feedback")
    submitted = st.form_submit_button("Submit")

# -------- HANDLE INPUT --------
if submitted:
    if review.strip() == "":
        st.warning("Please enter feedback")
    else:
        user_input = f"Rating: {rating}, Review: {review}"

        result = graph.invoke({"input": user_input})

        # SAVE REVIEW
        cursor.execute(
            "INSERT INTO reviews (rating, review, response) VALUES (?, ?, ?)",
            (rating, review, result["response"])
        )
        conn.commit()

        # LOGGING (FIXED)
        log_event(
            user_input,
            result.get("classification", "unknown"),
            result.get("ticket_id"),
            result.get("response"),
            "success"
        )

        st.success("✅ Submitted successfully!")
        st.info(f"Classification: {result['classification']}")

# -------- SHOW REVIEWS --------
st.subheader("📋 Customer Reviews")

cursor.execute("SELECT rating, review, response FROM reviews ORDER BY id DESC")
rows = cursor.fetchall()

if not rows:
    st.info("No reviews yet.")
else:
    for r in rows:
        st.markdown(f"### ⭐ {r[0]} / 5")
        st.write(f"💬 {r[1]}")

        if r[0] >= 4:
            st.success(r[2])
        else:
            st.error(r[2])

        st.divider()

# -------- DEBUG PANEL --------
st.subheader("🛠 Debug Panel")

if st.checkbox("Show Logs"):
    cursor.execute("""
        SELECT input, classification, ticket_id, status, timestamp
        FROM logs ORDER BY id DESC LIMIT 10
    """)
    logs = cursor.fetchall()

    for log in logs:
        st.write(f"🧾 Input: {log[0]}")
        st.write(f"🤖 Classification: {log[1]}")
        st.write(f"🎫 Ticket ID: {log[2]}")
        st.write(f"📊 Status: {log[3]}")
        st.write(f"⏱ Time: {log[4]}")
        st.divider()

# -------- METRICS --------
st.subheader("📊 Agent Performance")

cursor.execute("SELECT COUNT(*) FROM logs")
total = cursor.fetchone()[0]

cursor.execute("SELECT COUNT(*) FROM logs WHERE status='success'")
success = cursor.fetchone()[0]

success_rate = (success / total * 100) if total > 0 else 0

col1, col2 = st.columns(2)
col1.metric("Total Requests", total)
col2.metric("Success Rate", f"{success_rate:.2f}%")