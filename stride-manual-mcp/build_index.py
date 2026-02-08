from __future__ import annotations

import sqlite3
from pathlib import Path
import fitz  # PyMuPDF


HERE = Path(__file__).resolve().parent
PDF_PATH = HERE / "manual.pdf"
DB_PATH = HERE / "stride_manual.db"


def _ensure_fts5(con: sqlite3.Connection) -> None:
    # Verifica se FTS5 está disponível
    try:
        con.execute("CREATE VIRTUAL TABLE IF NOT EXISTS __fts5_test USING fts5(x);")
        con.execute("DROP TABLE __fts5_test;")
    except sqlite3.OperationalError as e:
        raise RuntimeError(
            "Seu SQLite não suporta FTS5. "
            "Instale um Python/SQLite com FTS5 ou me avise que eu te passo fallback (BM25 simples)."
        ) from e


def main() -> None:
    if not PDF_PATH.exists():
        raise FileNotFoundError(f"PDF não encontrado em: {PDF_PATH}")

    doc = fitz.open(str(PDF_PATH))

    con = sqlite3.connect(DB_PATH)
    con.execute("PRAGMA journal_mode=WAL;")
    _ensure_fts5(con)

    con.execute("DROP TABLE IF EXISTS pages;")
    con.execute("DROP TABLE IF EXISTS pages_fts;")

    con.execute("""
        CREATE TABLE pages (
            page INTEGER PRIMARY KEY,
            text TEXT NOT NULL
        );
    """)

    # FTS5 com conteúdo vinculado à tabela pages
    con.execute("""
        CREATE VIRTUAL TABLE pages_fts USING fts5(
            text,
            content='pages',
            content_rowid='page'
        );
    """)

    # Extrai por página
    for idx in range(doc.page_count):
        page_num = idx + 1
        text = doc.load_page(idx).get_text("text") or ""
        # Normalização leve
        text = " ".join(text.split())
        con.execute("INSERT INTO pages(page, text) VALUES (?, ?);", (page_num, text))
        con.execute("INSERT INTO pages_fts(rowid, text) VALUES (?, ?);", (page_num, text))

        if page_num % 50 == 0:
            print(f"Indexando... {page_num}/{doc.page_count}")

    con.commit()
    con.close()

    print(f"OK. DB gerado em: {DB_PATH}")


if __name__ == "__main__":
    main()
