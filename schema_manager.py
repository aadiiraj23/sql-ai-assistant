import sqlite3
from typing import List


DB_PATH = "ecommerce.db"


def get_schema_details(db_path: str = DB_PATH) -> str:
	"""Connect to the SQLite database at `db_path`, discover all user tables,
	collect their column names and types, and return a formatted string.

	Format per table:
	  Table: [table_name], Columns: col1 (TYPE), col2 (TYPE), ...
	"""
	parts: List[str] = []
	conn = sqlite3.connect(db_path)
	try:
		cur = conn.cursor()
		cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name;")
		tables = [row[0] for row in cur.fetchall()]

		for table in tables:
			cur.execute(f"PRAGMA table_info('{table}')")
			cols = cur.fetchall()
			# cols rows: (cid, name, type, notnull, dflt_value, pk)
			col_parts = [f"{col[1]} ({col[2]})" for col in cols]
			parts.append(f"Table: {table}, Columns: {', '.join(col_parts)}")

		return "\n".join(parts)
	finally:
		conn.close()


if __name__ == "__main__":
	try:
		output = get_schema_details()
		if not output:
			print("No user tables found in the database.")
		else:
			print(output)
	except sqlite3.Error as e:
		print(f"SQLite error: {e}")
	except Exception as e:
		print(f"Unexpected error: {e}")

