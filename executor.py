import sqlite3
from gemini_client import generate_sql

def execute_and_format(user_query):
    """
    Gets SQL from AI, runs it on ecommerce.db, returns (sql, list of dicts for results).
    """
    sql = generate_sql(user_query)
    conn = sqlite3.connect("ecommerce.db")
    try:
        cur = conn.cursor()
        cur.execute(sql)
        rows = cur.fetchall()
        headers = [desc[0] for desc in cur.description] if cur.description else []
        results = [dict(zip(headers, row)) for row in rows]
        return sql, results
    finally:
        conn.close()

def print_table(results):
    if not results:
        print("No results found.")
        return
    headers = results[0].keys()
    col_widths = {h: max(len(h), max(len(str(row[h])) for row in results)) for h in headers}
    header_row = " | ".join(f"{h:<{col_widths[h]}}" for h in headers)
    print(header_row)
    print("-+-".join("-" * col_widths[h] for h in headers))
    for row in results:
        print(" | ".join(f"{str(row[h]):<{col_widths[h]}}" for h in headers))

def run_query(user_query):
    """
    Generate SQL from user query, execute it on ecommerce.db, and return (sql, results).
    """
    from ml_indexer import get_relevant_schema
    context = get_relevant_schema(user_query)
    sql = generate_sql(user_query, context)
    conn = sqlite3.connect("ecommerce.db")
    try:
        cur = conn.cursor()
        cur.execute(sql)
        results = cur.fetchall()
        return sql, results
    finally:
        conn.close()

def format_results(sql_query, results):
    """
    Format query results into a readable string.
    """
    output = []
    output.append("=" * 60)
    output.append("Generated SQL:")
    output.append(sql_query)
    output.append("=" * 60)
    output.append("Results:")
    if not results:
        output.append("(No results)")
    else:
        for row in results:
            output.append(str(row))
    output.append("=" * 60)
    return "\n".join(output)

def main():
    while True:
        user_query = input("Ask your database a question: ")
        if not user_query.strip():
            print("Goodbye!")
            break
        try:
            sql, results = execute_and_format(user_query)
            print("\nGenerated SQL:")
            print(sql)
            print("\nResults:")
            print_table(results)
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    main()
