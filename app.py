import streamlit as st
import sqlite3
import pandas as pd

from llm import generate_sql
from db import get_relevant_schema

st.set_page_config(page_title="Chat with Data", layout="wide")

st.title(" Chat with Formula 1 Database")

conn = sqlite3.connect("C:/Users/Admin/python/chat_with_data/formula_1.sqlite")

question = st.text_input(
    "Ask your question:",
    placeholder="Example: Show race names with circuit names"
)

if st.button("Ask"):

    if question.strip() == "":
        st.warning("Please enter a question.")
    else:

        schema = get_relevant_schema(question)
        sql = generate_sql(question, schema)
        print(sql)
        
        st.subheader("Generated SQL")
        st.code(sql, language="sql")

        try:
            df = pd.read_sql_query(sql, conn)

            st.subheader("Results")
            st.dataframe(df)

        except Exception as e:
            st.error(f"SQL Error:\n{e}")

conn.close()