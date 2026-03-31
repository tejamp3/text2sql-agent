# ui/streamlit_app.py
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
import pandas as pd
import requests

API_URL = "http://localhost:8000/api/v1"

st.set_page_config(
    page_title = "Text-to-SQL Agent",
    page_icon  = "🤖",
    layout     = "wide"
)

st.title("Text-to-SQL Agent")
st.caption("Ask anything about your data in plain English")

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.header("Sample Questions")
    samples = [
        "Show me top 5 customers by number of orders",
        "What is the total revenue from delivered orders",
        "List all products with price less than 1000",
        "How many orders were placed last month",
        "Which city has the most customers",
        "Show me all Electronics products",
        "What is the average order value",
        "List customers from Maharashtra",
    ]
    for s in samples:
        if st.button(s, use_container_width=True):
            st.session_state["question"] = s

    st.divider()
    # Health check
    try:
        health = requests.get(f"{API_URL}/health", timeout=3).json()
        st.success(f"API: {health['api']}")
        st.success(f"LLM: {health['llm']}")
    except:
        st.error("API not reachable. Start uvicorn first.")

# ── Main Input ────────────────────────────────────────────────────────────────
question = st.text_input(
    "Your question:",
    value    = st.session_state.get("question", ""),
    placeholder = "e.g. Show me top 5 customers by revenue"
)

if st.button("Ask", type="primary") and question:
    with st.spinner("Thinking..."):
        try:
            response = requests.post(
                f"{API_URL}/query",
                json    = {"question": question},
                timeout = 120
            ).json()

            if response["success"]:
                # Show SQL
                st.subheader("Generated SQL")
                st.code(response["sql"], language="sql")

                # Show summary
                st.info(response["summary"])

                # Show results as table
                if response["data"]["rows"]:
                    st.subheader("Results")
                    df = pd.DataFrame(
                        response["data"]["rows"],
                        columns = response["data"]["columns"]
                    )
                    st.dataframe(df, use_container_width=True)
                    st.caption(f"{response['data']['row_count']} row(s) returned")
                else:
                    st.warning("No results found.")
            else:
                st.error(f"Error: {response['error']}")
                if response.get("sql"):
                    st.code(response["sql"], language="sql")

        except requests.exceptions.ConnectionError:
            st.error("Cannot connect to API. Make sure uvicorn is running.")
        except Exception as e:
            st.error(f"Something went wrong: {e}")