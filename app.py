import sqlite3
import pandas as pd
import streamlit as st
from io import BytesIO

from gemini_client import generate_sql, generate_natural_answer
from executor import run_query, format_results
from ml_indexer import get_relevant_schema


# Page configuration
st.set_page_config(
    page_title="Universal SQL AI Assistant",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.title("🤖 Universal SQL AI Assistant")
st.markdown("Ask natural language questions about your data. AI generates SQL, executes it, and explains results.")

# ============================================================================
# SIDEBAR: Database Selection & CSV Upload
# ============================================================================
st.sidebar.header("📊 Data Source")

uploaded_file = st.sidebar.file_uploader(
    "Upload a CSV file (or use default ecommerce.db)",
    type=["csv"],
    help="Upload your own CSV to query. If not provided, uses the default ecommerce database.",
)

# Determine which database to use
if uploaded_file is not None:
    # Load CSV and create temporary SQLite table
    try:
        df = pd.read_csv(uploaded_file)
        st.sidebar.success(f"✅ Loaded {len(df)} rows, {len(df.columns)} columns")

        # Show preview
        with st.sidebar.expander("📋 Preview Data", expanded=True):
            st.dataframe(df.head(5), use_container_width=True)

        # Store in session state for later use
        st.session_state.df_upload = df
        st.session_state.use_custom_db = True
        st.session_state.db_path = ":memory:"

    except Exception as e:
        st.sidebar.error(f"❌ Error loading CSV: {e}")
        st.session_state.use_custom_db = False
        st.session_state.db_path = "ecommerce.db"
else:
    st.sidebar.info("Using default ecommerce.db")
    st.session_state.use_custom_db = False
    st.session_state.db_path = "ecommerce.db"

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []
if "db_path" not in st.session_state:
    st.session_state.db_path = "ecommerce.db"

# ============================================================================
# MAIN CHAT INTERFACE
# ============================================================================

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input
user_query = st.chat_input("Ask a question about your data...")

if user_query:
    # Add user message to history
    st.session_state.messages.append({"role": "user", "content": user_query})
    with st.chat_message("user"):
        st.markdown(user_query)

    # Process the query
    with st.spinner("🔍 Analyzing data..."):
        try:
            # If custom CSV was uploaded, create temp table
            if st.session_state.use_custom_db:
                df_upload = st.session_state.df_upload
                conn = sqlite3.connect(":memory:")
                df_upload.to_sql("uploaded_data", conn, if_exists="replace", index=False)
                conn.close()

                # Override the database path for this session
                original_db = st.session_state.db_path
                st.session_state.db_path = ":memory:"

            # Generate context for SQL
            context = get_relevant_schema(user_query)
            # Generate SQL
            sql_query = generate_sql(user_query, context)

            # Execute query (adapted for custom DB if needed)
            if st.session_state.use_custom_db:
                # Execute against in-memory DB
                conn = sqlite3.connect(":memory:")
                df_upload.to_sql("uploaded_data", conn, if_exists="replace", index=False)
                cur = conn.cursor()
                cur.execute(sql_query)
                results = cur.fetchall()
                conn.close()
            else:
                # Execute against ecommerce.db
                # Use the same context for SQL generation
                sql_query, results = run_query(user_query)

            # Generate natural language answer
            natural_answer = generate_natural_answer(user_query, results)

            # Display results in chat
            assistant_response = f"**Answer:** {natural_answer}\n\n"
            assistant_response += f"**Data:** {len(results)} rows returned"

            with st.chat_message("assistant"):
                st.markdown(natural_answer)

                # Show SQL in expander
                with st.expander("📋 View SQL Query"):
                    st.code(sql_query, language="sql")

                # Show raw data if there are results
                if results:
                    with st.expander("📊 View Raw Data"):
                        results_df = pd.DataFrame(results)
                        st.dataframe(results_df, use_container_width=True)
                else:
                    st.info("No results returned from the query.")

            # Add assistant response to history
            st.session_state.messages.append(
                {"role": "assistant", "content": assistant_response}
            )

        except Exception as e:
            st.error(f"❌ Error processing query: {e}")
            error_msg = f"Error: {str(e)}"
            st.session_state.messages.append({"role": "assistant", "content": error_msg})

# ============================================================================
# FOOTER
# ============================================================================
st.sidebar.markdown("---")
st.sidebar.markdown(
    """
### ℹ️ How it works:
1. Upload a CSV or use the default ecommerce database
2. Ask a natural language question
3. AI generates & executes SQL
4. See results and human-friendly explanation
"""
)
