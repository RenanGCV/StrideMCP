from __future__ import annotations

import re
import sqlite3
from pathlib import Path
from typing import Any

from mcp.server.fastmcp import FastMCP


HERE = Path(__file__).resolve().parent
DB_PATH = HERE / "stride_manual.db"

mcp = FastMCP("stride-manual")


def _open_db() -> sqlite3.Connection:
    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"Banco não encontrado em {DB_PATH}. Rode primeiro: python tools/stride-manual-mcp/build_index.py"
        )
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con


def _make_snippet(text: str, query: str, max_len: int = 260) -> str:
    # Snippet bem simples: tenta achar ocorrência e recortar em volta
    q = query.strip()
    if not q:
        return text[:max_len]

    # escolhe o primeiro termo "relevante"
    term = re.split(r"\s+", q)[0]
    m = re.search(re.escape(term), text, flags=re.IGNORECASE)
    if not m:
        return text[:max_len]

    start = max(0, m.start() - max_len // 2)
    end = min(len(text), start + max_len)
    snippet = text[start:end].strip()
    if start > 0:
        snippet = "…" + snippet
    if end < len(text):
        snippet = snippet + "…"
    return snippet


@mcp.tool()
def manual_search(query: str, top_k: int = 8) -> list[dict[str, Any]]:
    """
    Busca no manual (PDF indexado) e retorna páginas prováveis com snippet.
    """
    query = (query or "").strip()
    if not query:
        return []

    # FTS5: converte espaços em AND para melhorar precisão
    fts_query = " AND ".join([w for w in re.split(r"\s+", query) if w])

    with _open_db() as con:
        rows = con.execute(
            """
            SELECT pages.page as page, pages.text as text
            FROM pages_fts
            JOIN pages ON pages.page = pages_fts.rowid
            WHERE pages_fts MATCH ?
            LIMIT ?;
            """,
            (fts_query, top_k),
        ).fetchall()

    results: list[dict[str, Any]] = []
    for r in rows:
        page = int(r["page"])
        text = str(r["text"])
        results.append(
            {
                "page": page,
                "snippet": _make_snippet(text, query),
            }
        )
    return results


@mcp.tool()
def manual_get_page(page: int) -> dict[str, Any]:
    """
    Retorna o texto integral (normalizado) de uma página do manual.
    """
    if page <= 0:
        raise ValueError("page deve ser >= 1")

    with _open_db() as con:
        row = con.execute("SELECT page, text FROM pages WHERE page = ?;", (page,)).fetchone()

    if not row:
        return {"page": page, "text": "", "found": False}

    return {"page": int(row["page"]), "text": str(row["text"]), "found": True}


@mcp.tool()
def manual_get_pages(start_page: int, end_page: int) -> dict[str, Any]:
    """
    Retorna um intervalo de páginas (inclusive). Útil para exemplos completos.
    """
    if start_page <= 0 or end_page <= 0 or end_page < start_page:
        raise ValueError("intervalo inválido")

    with _open_db() as con:
        rows = con.execute(
            "SELECT page, text FROM pages WHERE page BETWEEN ? AND ? ORDER BY page ASC;",
            (start_page, end_page),
        ).fetchall()

    return {
        "start_page": start_page,
        "end_page": end_page,
        "pages": [{"page": int(r["page"]), "text": str(r["text"])} for r in rows],
    }


if __name__ == "__main__":
    # stdio por padrão (o VS Code conversa assim)
    mcp.run()
