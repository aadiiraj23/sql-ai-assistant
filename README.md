# AI-Powered SQL Data Assistant

A universal, AI-driven SQL assistant that lets you ask natural language questions about your data and get instant, accurate SQL queries and results. Powered by Groq Llama 3.3 and a modern Streamlit UI.

---

## Features

- **Text-to-SQL**: Instantly convert natural language questions into executable SQL queries.
- **Groq Llama 3.3 Integration**: Leverages the power of Groq's Llama 3.3-70B model for advanced language understanding and SQL generation.
- **Streamlit UI**: Clean, interactive web interface for seamless user experience.
- **SQLite Support**: Query your own database or upload CSVs for ad-hoc analysis.

---

## Setup

1. **Clone the Repository**

   ```bash
   git clone https://github.com/your-username/ai-sql-data-assistant.git
   cd ai-sql-data-assistant
   ```

2. **Install Requirements**

   It is recommended to use a virtual environment:

   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Set Up Environment Variables**

   Create a `.env` file in the project root with your Groq API key:

   ```env
   GROQ_API_KEY=your_groq_api_key_here
   ```

4. **Run the App**

   ```bash
   streamlit run app.py
   ```

---

## Tech Stack

- **Python**: Core application logic
- **Groq API**: Llama 3.3-70B for text-to-SQL and natural language processing
- **SQLite**: Local database engine
- **Streamlit**: Interactive web UI

---

## License

MIT License
