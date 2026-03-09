import streamlit as st
import requests
import uuid
import pandas as pd

# --------------------------------------------------
# Page Config
# --------------------------------------------------
st.set_page_config(page_title="AI Revenue Agent", layout="wide")
st.title("📊 AI Revenue Intelligence Agent")

# --------------------------------------------------
# Session Management
# --------------------------------------------------
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

if "messages" not in st.session_state:
    st.session_state.messages = []

# --------------------------------------------------
# Display Chat History (TEXT ONLY)
# --------------------------------------------------
for msg in st.session_state.messages:
    with st.chat_message(
        msg["role"],
        avatar="🧑" if msg["role"] == "user" else "🤖"
    ):
        st.write(msg["content"])

# --------------------------------------------------
# User Input
# --------------------------------------------------
user_input = st.chat_input("Ask about revenue, margin, customers...")

if user_input:

    # Store user message
    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

    with st.chat_message("user", avatar="🧑"):
        st.write(user_input)

    # Assistant Response
    with st.chat_message("assistant", avatar="🤖"):
        with st.spinner("Analyzing data..."):

            assistant_text = ""

            try:
                response = requests.post(
                    "http://127.0.0.1:8000/ask",
                    params={
                        "session_id": st.session_state.session_id,
                        "question": user_input
                    }
                )

                if response.status_code != 200:
                    st.error("Backend error.")
                    assistant_text = "Backend error occurred."

                else:
                    data = response.json()

                    # ---------------------------------
                    # LIST → Table
                    # ---------------------------------
                    if isinstance(data, list):
                        df = pd.DataFrame(data)

                        if len(df) == 1:
                            st.dataframe(df, use_container_width=True)
                        else:
                            st.dataframe(df, use_container_width=True)

                            # Optional auto chart
                            if "monthly_revenue" in df.columns and "month" in df.columns:
                                st.line_chart(
                                    df.set_index("month")["monthly_revenue"]
                                )

                        assistant_text = f"Returned {len(data)} records."

                    # ---------------------------------
                    # DICT → Smart Handling
                    # ---------------------------------
                    elif isinstance(data, dict):

                        # Case 1: Text response
                        if "response" in data and isinstance(data["response"], str):
                            st.write(data["response"])
                            assistant_text = data["response"]

                        else:
                            # Separate numeric and non-numeric
                            numeric_items = {
                                k: v for k, v in data.items()
                                if isinstance(v, (int, float))
                            }

                            text_items = {
                                k: v for k, v in data.items()
                                if isinstance(v, str)
                            }

                            # Render metrics only for numeric values
                            if numeric_items:
                                cols = st.columns(len(numeric_items))
                                for i, (k, v) in enumerate(numeric_items.items()):
                                    cols[i].metric(
                                        label=k.replace("_", " ").title(),
                                        value=v
                                    )

                            # Render text normally
                            for k, v in text_items.items():
                                st.write(f"**{k.replace('_',' ').title()}**: {v}")

                            assistant_text = "Response displayed above."

                    # ---------------------------------
                    # Fallback
                    # ---------------------------------
                    else:
                        st.write(data)
                        assistant_text = str(data)

            except Exception as e:
                st.error(f"Error: {e}")
                assistant_text = "Something went wrong."

    # Store assistant message (TEXT ONLY)
    st.session_state.messages.append({
        "role": "assistant",
        "content": assistant_text
    })