"""SQLite persistence for the initial catalog implementation."""

import json
import sqlite3
from pathlib import Path
from uuid import uuid4

from carved_sigil.domain.entities import Symbol, SymbolVariant
from carved_sigil.domain.vectors import VectorRepresentation


class CatalogRepository:
    def __init__(self, database_path: str | Path = "var/carved_sigil.sqlite3") -> None:
        self.database_path = Path(database_path)
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def _initialize(self) -> None:
        with self._connect() as connection:
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS symbols (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    description TEXT,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS variants (
                    id TEXT PRIMARY KEY,
                    symbol_id TEXT NOT NULL REFERENCES symbols(id) ON DELETE CASCADE,
                    name TEXT NOT NULL,
                    description TEXT,
                    vector_json TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                CREATE INDEX IF NOT EXISTS idx_variants_symbol_id ON variants(symbol_id);
                """
            )

    def create_symbol(self, name: str, description: str | None) -> Symbol:
        symbol_id = str(uuid4())
        with self._connect() as connection:
            connection.execute(
                "INSERT INTO symbols (id, name, description) VALUES (?, ?, ?)",
                (symbol_id, name, description),
            )
            row = connection.execute("SELECT * FROM symbols WHERE id = ?", (symbol_id,)).fetchone()
        return self._symbol(row)

    def get_symbol(self, symbol_id: str) -> Symbol | None:
        with self._connect() as connection:
            row = connection.execute("SELECT * FROM symbols WHERE id = ?", (symbol_id,)).fetchone()
        return self._symbol(row) if row else None

    def list_symbols(self) -> list[Symbol]:
        with self._connect() as connection:
            rows = connection.execute("SELECT * FROM symbols ORDER BY name").fetchall()
        return [self._symbol(row) for row in rows]

    def create_variant(
        self, symbol_id: str, name: str, description: str | None, vector: VectorRepresentation
    ) -> SymbolVariant | None:
        if self.get_symbol(symbol_id) is None:
            return None
        variant_id = str(uuid4())
        with self._connect() as connection:
            connection.execute(
                """INSERT INTO variants (id, symbol_id, name, description, vector_json)
                   VALUES (?, ?, ?, ?, ?)""",
                (variant_id, symbol_id, name, description, vector.model_dump_json()),
            )
            row = connection.execute("SELECT * FROM variants WHERE id = ?", (variant_id,)).fetchone()
        return self._variant(row)

    def list_variants(self) -> list[SymbolVariant]:
        with self._connect() as connection:
            rows = connection.execute("SELECT * FROM variants ORDER BY name").fetchall()
        return [self._variant(row) for row in rows]

    @staticmethod
    def _symbol(row: sqlite3.Row) -> Symbol:
        return Symbol(row["id"], row["name"], row["description"], row["created_at"])

    @staticmethod
    def _variant(row: sqlite3.Row) -> SymbolVariant:
        return SymbolVariant(
            row["id"], row["symbol_id"], row["name"], row["description"],
            VectorRepresentation.model_validate_json(row["vector_json"]), row["created_at"]
        )
