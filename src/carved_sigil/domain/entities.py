"""Domain entities shared by catalog and recognition modules."""

from dataclasses import dataclass
from datetime import datetime, timezone

from carved_sigil.domain.vectors import VectorRepresentation


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


@dataclass(frozen=True)
class Symbol:
    id: str
    name: str
    description: str | None
    created_at: str


@dataclass(frozen=True)
class SymbolVariant:
    id: str
    symbol_id: str
    name: str
    description: str | None
    vector: VectorRepresentation
    created_at: str
