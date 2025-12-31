#!/usr/bin/env python
"""Quick health check for the SQL Query Generator app."""

import sys

print("🔍 Checking dependencies...\n")

checks = []

# Check 1: SQLite & ecommerce.db
try:
    import sqlite3
    conn = sqlite3.connect("ecommerce.db")
    cur = conn.cursor()
    cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [row[0] for row in cur.fetchall()]
    conn.close()
    checks.append(("✅ SQLite & ecommerce.db", f"Found {len(tables)} tables: {tables}"))
except Exception as e:
    checks.append(("❌ SQLite & ecommerce.db", str(e)))

# Check 2: schema_manager.py
try:
    from schema_manager import get_schema_details
    schema = get_schema_details()
    checks.append(("✅ schema_manager.py", "Schema discovery working"))
except Exception as e:
    checks.append(("❌ schema_manager.py", str(e)))

# Check 3: ml_indexer.py
try:
    import os
    if os.path.exists("schema_index.faiss") and os.path.exists("schema_map.json"):
        from ml_indexer import get_relevant_schema
        result = get_relevant_schema("What products are there?")
        checks.append(("✅ ml_indexer.py", "FAISS index working"))
    else:
        checks.append(("⚠️  ml_indexer.py", "Index files not found (need to run ml_indexer.py first)"))
except Exception as e:
    checks.append(("❌ ml_indexer.py", str(e)))

# Check 4: gemini_client.py
try:
    from gemini_client import generate_sql, generate_natural_answer
    checks.append(("✅ gemini_client.py", "Functions imported successfully"))
except Exception as e:
    checks.append(("❌ gemini_client.py", str(e)))

# Check 5: executor.py
try:
    from executor import run_query
    checks.append(("✅ executor.py", "Executor imported successfully"))
except Exception as e:
    checks.append(("❌ executor.py", str(e)))

# Check 6: Streamlit
try:
    import streamlit
    checks.append(("✅ Streamlit", f"Version {streamlit.__version__}"))
except Exception as e:
    checks.append(("❌ Streamlit", str(e)))

# Check 7: Google Genai
try:
    from google import genai
    checks.append(("✅ google-genai", "Imported successfully"))
except Exception as e:
    checks.append(("❌ google-genai", str(e)))

# Check 8: Sentence Transformers
try:
    from sentence_transformers import SentenceTransformer
    checks.append(("✅ sentence-transformers", "Imported successfully"))
except Exception as e:
    checks.append(("❌ sentence-transformers", str(e)))

# Check 9: FAISS
try:
    import faiss
    checks.append(("✅ faiss-cpu", "Imported successfully"))
except Exception as e:
    checks.append(("❌ faiss-cpu", str(e)))

# Check 10: .env file
try:
    from dotenv import load_dotenv
    import os
    load_dotenv()
    api_key = os.getenv("GOOGLE_API_KEY")
    if api_key:
        checks.append(("✅ .env file", "GOOGLE_API_KEY configured"))
    else:
        checks.append(("⚠️  .env file", "GOOGLE_API_KEY not set"))
except Exception as e:
    checks.append(("❌ .env file", str(e)))

# Print results
print("=" * 70)
for check_name, status in checks:
    print(f"{check_name:<40} {status}")
print("=" * 70)

# Summary
failed = sum(1 for name, _ in checks if name.startswith("❌"))
warning = sum(1 for name, _ in checks if name.startswith("⚠️"))

if failed == 0 and warning == 0:
    print("\n✅ All systems go! The app should work perfectly.")
    sys.exit(0)
elif failed == 0:
    print(f"\n⚠️  {warning} warning(s) found. The app may have limited functionality.")
    print("   Run ml_indexer.py if you haven't already.")
    sys.exit(0)
else:
    print(f"\n❌ {failed} error(s) found. Please fix these issues before running the app.")
    sys.exit(1)
