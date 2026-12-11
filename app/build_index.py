
import re
import json
import numpy as np
import faiss

from pathlib import Path
from .embeddings import embed_batch

ROOT = Path(__file__).resolve().parents[1]

CORPUS = ROOT / "corpus" / "guidelines"
INDEX_DIR = ROOT / "index"

FAISS_INDEX = INDEX_DIR / "rag_index.faiss"
METADATA_FILE = INDEX_DIR / "rag_metadata.json"


def load_chunks():
    docs = []

    for p in sorted(CORPUS.glob("*.md")):
        text = p.read_text(encoding="utf-8")

        parts = re.split(r"\n(?=## )", text)

        title = parts[0].splitlines()[0].strip("# ").strip()

        section = "Preamble"
        buf = []

        for part in parts:
            if part.startswith("## "):

                if buf:
                    chunk_text = "\n".join(buf).strip()

                    if chunk_text:
                        docs.append({
                            "path": p.name,
                            "title": title,
                            "section": section,
                            "text": chunk_text
                        })

                lines = part.splitlines()
                section = lines[0].replace("## ", "").strip()
                buf = lines[1:]

            else:
                buf = part.splitlines()[1:]

        if buf:
            chunk_text = "\n".join(buf).strip()

            if chunk_text:
                docs.append({
                    "path": p.name,
                    "title": title,
                    "section": section,
                    "text": chunk_text
                })

    return docs


def build_index():

    print("Loading guideline documents...")

    docs = load_chunks()

    if not docs:
        raise ValueError("No guideline documents found!")

    print(f"Loaded {len(docs)} document chunks.")

    print("Generating embeddings...")

    embeddings = embed_batch([d["text"] for d in docs])

    embeddings = np.ascontiguousarray(
        embeddings.astype(np.float32)
    )

    dimension = embeddings.shape[1]

    print(f"Embedding dimension: {dimension}")

    print("Creating FAISS index...")

    # Inner product on normalized vectors = cosine similarity
    index = faiss.IndexFlatIP(dimension)

    index.add(embeddings)

    INDEX_DIR.mkdir(parents=True, exist_ok=True)

    print("Saving FAISS index...")

    faiss.write_index(index, str(FAISS_INDEX))

    print("Saving document metadata...")

    with open(METADATA_FILE, "w", encoding="utf-8") as f:
        json.dump(docs, f, indent=2, ensure_ascii=False)

    print("\nIndexing completed successfully!")

    print(f"Total chunks: {index.ntotal}")
    print(f"Dimensions: {dimension}")
    print(f"FAISS index: {FAISS_INDEX}")
    print(f"Metadata: {METADATA_FILE}")


if __name__ == "__main__":
    build_index()
