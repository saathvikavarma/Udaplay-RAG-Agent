# Udaplay RAG + Agent Project (Submission Pack)

This folder is structured to satisfy the rubric requirements.

## Part 1 — RAG Dataset → Vector DB → Semantic Search
- Notebook: **notebooks/Udaplay_01_solution_project.ipynb**
- Loads local game JSON files (place them under `data/raw/`)
- Processes & formats game records into chunkable text documents
- Builds embeddings and stores them in a **persistent ChromaDB** directory (`vectorstore/chroma/`)
- Demonstrates **semantic search** queries

## Part 2 — Stateful Agent with Tools + Web Fallback
- Notebook: **notebooks/Udaplay_02_solution_project.ipynb**
- Implements 3 tools:
  1) Retrieval from vector DB
  2) Retrieval quality evaluation
  3) Web search fallback tool (Tavily or any API)
- Builds a **stateful agent** that maintains conversation context and uses a simple **state machine**
- Runs at least **3 example queries** and logs tool usage + final cited answers

---

## Quick Start

1) Install dependencies:
```bash
pip install -r requirements.txt
```

2) Put the provided game JSON files into:
```
./data/raw/
```

3) Execute notebooks and generate outputs:
```bash
python make_submission_zip.py --execute
```

This will:
- Execute both notebooks (saving outputs in-place)
- Export HTML copies under `outputs/`
- Create a zip ready to upload: `Udaplay_submission.zip`

Generated on: 2026-04-22 12:11:40
