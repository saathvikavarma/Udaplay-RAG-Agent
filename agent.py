"""Stateful Udaplay agent.

    Minimal state machine:
    - RETRIEVE -> EVALUATE -> (ANSWER_INTERNAL | WEB_FALLBACK) -> ANSWER_FINAL

    Conversation memory is stored in self.history.
    """

    from __future__ import annotations

    from dataclasses import dataclass
    from typing import Any, Dict, List

    from .tools import retrieve_games, evaluate_retrieval, web_search


    @dataclass
    class AgentTurn:
        user: str
        state_trace: List[str]
        tool_trace: List[Dict[str, Any]]
        final_answer: str


    class UdaplayAgent:
        def __init__(self, collection):
            self.collection = collection
            self.history: List[AgentTurn] = []

        def _format_citations(self, metas: List[Dict[str, Any]]) -> str:
            cites = []
            for m in metas:
                parts = []
                if 'title' in m and m['title']:
                    parts.append(str(m['title']))
                if 'source' in m and m['source']:
                    parts.append(str(m['source']))
                if parts:
                    cites.append(' - '.join(parts))
            if not cites:
                return ''
            unique = list(dict.fromkeys(cites))
            return '
'.join([f"[{i+1}] {c}" for i, c in enumerate(unique[:5])])

        def answer(self, user_query: str, k: int = 5) -> AgentTurn:
            state_trace: List[str] = []
            tool_trace: List[Dict[str, Any]] = []

            state_trace.append('RETRIEVE')
            retrieval = retrieve_games(self.collection, user_query, k=k)
            tool_trace.append({
                'tool': 'retrieve_games',
                'query': user_query,
                'k': k,
                'top_distance': retrieval.distances[0] if retrieval.distances else None
            })

            state_trace.append('EVALUATE')
            eval_result = evaluate_retrieval(retrieval)
            tool_trace.append({'tool': 'evaluate_retrieval', **eval_result})

            if eval_result['ok']:
                state_trace.append('ANSWER_INTERNAL')
                snippets = retrieval.documents[:3]
                citations = self._format_citations(retrieval.metadatas[:3])
                final = (
                    "Answer (from internal game database):
"
                    + "
".join([f"- {s}" for s in snippets])
                    + ("

Citations:
" + citations if citations else "")
                )
            else:
                state_trace.append('WEB_FALLBACK')
                results = web_search(user_query, k=5)
                tool_trace.append({'tool': 'web_search', 'results_count': len(results)})

                state_trace.append('ANSWER_FINAL')
                lines, cites = [], []
                for i, r in enumerate(results[:5]):
                    title = r.get('title') or 'Result'
                    url = r.get('url') or ''
                    snippet = r.get('content') or r.get('snippet') or ''
                    lines.append(f"- {title}: {snippet[:240].strip()}...")
                    if url:
                        cites.append(f"[{i+1}] {title} — {url}")
                final = "Answer (via web fallback):
" + "
".join(lines) + ("

Citations:
" + "
".join(cites) if cites else "")

            turn = AgentTurn(user=user_query, state_trace=state_trace, tool_trace=tool_trace, final_answer=final)
            self.history.append(turn)
            return turn
