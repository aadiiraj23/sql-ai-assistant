import os
from groq import Groq
from dotenv import load_dotenv

# Load variables from .env
load_dotenv()

# Initialize the Groq client
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def generate_sql(user_query, context):
    """Generates a raw SQL query using Groq."""
    try:
        chat_completion = client.chat.completions.create(
            messages=[
                {
                    "role": "system",
                    "content": f"You are a SQL expert. Use this schema: {context}. Return ONLY raw SQL for SQLite. No markdown, no backticks."
                },
                {
                    "role": "user",
                    "content": user_query,
                }
            ],
            model="llama-3.3-70b-versatile",
        )
        # Clean the output to ensure it's just the query
        sql_query = chat_completion.choices[0].message.content.strip()
        return sql_query.replace("```sql", "").replace("```", "").strip()
    except Exception as e:
        return f"Error generating SQL: {str(e)}"

def generate_natural_answer(user_query, results):
    """Turns database rows into a human sentence."""
    try:
        chat_completion = client.chat.completions.create(
            messages=[
                {
                    "role": "system",
                    "content": "You are a helpful data assistant. Summarize the following data results into a 1-sentence answer."
                },
                {
                    "role": "user",
                    "content": f"Question: {user_query}\nData: {results}",
                }
            ],
            model="llama-3.3-70b-versatile",
        )
        return chat_completion.choices[0].message.content.strip()
    except Exception as e:
        return f"Could not generate summary: {str(e)}"