"""Udaplay agent tools.

Implements:
1) retrieve_games: semantic retrieval from ChromaDB
2) evaluate_retrieval: quality check of retrieved docs
3) web_search: fallback search using a web search API (Tavily recommended)

You can import these into the notebook agent workflow.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List

import os
import requests


@dataclass
class RetrievalResult:
    query: str
    documents: List[str]
    metadatas: List[Dict[str, Any]]
    distances: List[float]


def retrieve_games(collection, query: str, k: int = 5) -> RetrievalResult:
    """Retrieve semantically similar game documents from a Chroma collection."""
    res = collection.query(query_texts=[query], n_results=k)
    docs = res.get('documents', [[]])[0]
    metas = res.get('metadatas', [[]])[0]
    dists = res.get('distances', [[]])[0]
    return RetrievalResult(query=query, documents=docs, metadatas=metas, distances=dists)


def evaluate_retrieval(result: RetrievalResult, max_distance: float = 0.55, min_docs: int = 2) -> Dict[str, Any]:
    """Heuristic evaluation for retrieval quality."""
    docs_found = len(result.documents)
    top_distance = float(result.distances[0]) if result.distances else 1.0

    if docs_found < min_docs:
        return {"ok": False, "reason": f"Too few documents ({docs_found}<{min_docs})", "top_distance": top_distance, "docs_found": docs_found}

    if top_distance > max_distance:
        return {"ok": False, "reason": f"Top match distance too high ({top_distance:.3f}>{max_distance})", "top_distance": top_distance, "docs_found": docs_found}

    return {"ok": True, "reason": "Retrieval looks good", "top_distance": top_distance, "docs_found": docs_found}


def web_search(query: str, k: int = 5) -> List[Dict[str, Any]]:
    """Web search via Tavily API.

    Set env var: TAVILY_API_KEY
    Returns list of results (title/url/content).
    """
    api_key = os.getenv('TAVILY_API_KEY')
    if not api_key:
        raise RuntimeError('TAVILY_API_KEY is not set. Add it to your environment or .env file.')

    url = 'https://api.tavily.com/search'
    payload = {
        'api_key': api_key,
        'query': query,
        'max_results': k,
        'search_depth': 'basic'
    }
    r = requests.post(url, json=payload, timeout=30)
    r.raise_for_status()
    data = r.json()
    return data.get('results', [])
