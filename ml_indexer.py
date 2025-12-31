import json
import os
from typing import List

import numpy as np

try:
    from sentence_transformers import SentenceTransformer
except Exception as e:
    raise ImportError(
        "Missing package 'sentence_transformers'. Install with: pip install sentence-transformers"
    ) from e

try:
    import faiss
except Exception as e:
    raise ImportError("Missing package 'faiss'. Install with: pip install faiss-cpu (or faiss)") from e

from schema_manager import get_schema_details


DEFAULT_INDEX_PATH = "schema_index.faiss"
DEFAULT_MAP_PATH = "schema_map.json"
DEFAULT_MODEL_NAME = "all-MiniLM-L6-v2"


def _parse_schema_lines(schema_text: str) -> List[dict]:
    """Parse lines produced by `get_schema_details()` into a list of dicts

    Each dict: {"name": table_name, "description": full_line}
    """
    items = []
    if not schema_text:
        return items
    for line in schema_text.splitlines():
        line = line.strip()
        if not line:
            continue
        # Expect format: Table: table_name, Columns: ...
        if line.lower().startswith("table:"):
            # split only on first comma so descriptions with commas are preserved
            first_comma = line.find(",")
            if first_comma != -1:
                table_part = line[:first_comma]
                # table_part looks like 'Table: users'
                table_name = table_part.split(":", 1)[1].strip()
            else:
                # fallback
                parts = line.split()
                table_name = parts[1] if len(parts) > 1 else line
            items.append({"name": table_name, "description": line})
        else:
            # If format unexpected, put entire line as description and derive a safe name
            safe_name = line.split(",", 1)[0][:50]
            items.append({"name": safe_name, "description": line})
    return items


def build_schema_index(
    db_path: str = "ecommerce.db",
    index_path: str = DEFAULT_INDEX_PATH,
    map_path: str = DEFAULT_MAP_PATH,
    model_name: str = DEFAULT_MODEL_NAME,
    normalize: bool = True,
):
    """Builds and saves a FAISS index over table schema descriptions.

    - Reads schema via `get_schema_details(db_path)`
    - Embeds each table description with SentenceTransformer
    - Normalizes embeddings (for cosine similarity) and writes a FAISS index
    - Saves a JSON mapping with table names and descriptions
    """
    schema_text = get_schema_details(db_path)
    items = _parse_schema_lines(schema_text)

    if not items:
        raise RuntimeError("No tables found in the database to index.")

    model = SentenceTransformer(model_name)

    descriptions = [it["description"] for it in items]
    names = [it["name"] for it in items]

    # Compute embeddings
    embeddings = model.encode(descriptions, convert_to_numpy=True)
    embeddings = np.array(embeddings, dtype=np.float32)

    if normalize:
        norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
        norms = np.clip(norms, 1e-8, None)
        embeddings = embeddings / norms

    dim = embeddings.shape[1]

    # Create FAISS index for inner-product (cosine if normalized)
    index = faiss.IndexFlatIP(dim)
    index.add(embeddings)

    # Save index (overwrite if exists)
    if os.path.exists(index_path):
        try:
            os.remove(index_path)
        except Exception:
            pass
    faiss.write_index(index, index_path)

    # Save mapping
    mapping = {"tables": []}
    for i, name in enumerate(names):
        mapping["tables"].append({"id": i, "name": name, "description": descriptions[i]})

    with open(map_path, "w", encoding="utf-8") as f:
        json.dump(mapping, f, indent=2, ensure_ascii=False)

    return index_path, map_path


def _load_index_and_map(index_path: str = DEFAULT_INDEX_PATH, map_path: str = DEFAULT_MAP_PATH):
    if not os.path.exists(index_path):
        raise FileNotFoundError(f"FAISS index not found at '{index_path}'. Run build_schema_index() first.")
    if not os.path.exists(map_path):
        raise FileNotFoundError(f"Schema map not found at '{map_path}'. Run build_schema_index() first.")

    index = faiss.read_index(index_path)
    with open(map_path, "r", encoding="utf-8") as f:
        mapping = json.load(f)
    return index, mapping


def get_relevant_schema(
    query: str,
    top_k: int = 2,
    index_path: str = DEFAULT_INDEX_PATH,
    map_path: str = DEFAULT_MAP_PATH,
    model_name: str = DEFAULT_MODEL_NAME,
) -> str:
    """Given a natural language `query`, return the schema descriptions for the
    top `top_k` most relevant tables as a single string (newline-separated).
    """
    index, mapping = _load_index_and_map(index_path=index_path, map_path=map_path)

    model = SentenceTransformer(model_name)
    q_emb = model.encode([query], convert_to_numpy=True).astype(np.float32)
    # Normalize to match index construction
    q_emb = q_emb / np.clip(np.linalg.norm(q_emb, axis=1, keepdims=True), 1e-8, None)

    D, I = index.search(q_emb, top_k)
    idxs = I[0].tolist()

    rows = []
    table_list = mapping.get("tables", [])
    for idx in idxs:
        if idx < 0:
            continue
        if idx < len(table_list):
            rows.append(table_list[idx]["description"])

    return "\n".join(rows)


if __name__ == "__main__":
    # Build the index and run a quick sample query
    print("Building schema FAISS index from 'ecommerce.db'...")
    try:
        idx_path, map_path = build_schema_index()
        print(f"Saved FAISS index to: {idx_path}")
        print(f"Saved schema mapping to: {map_path}")

        # Quick test queries
        test_queries = [
            "Which tables store product information?",
            "What columns are in orders?",
        ]
        for q in test_queries:
            print(f"\nQuery: {q}")
            res = get_relevant_schema(q)
            print(res)
    except Exception as e:
        print(f"Error: {e}")
