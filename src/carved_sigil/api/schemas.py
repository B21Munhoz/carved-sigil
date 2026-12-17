from pydantic import BaseModel, Field

from carved_sigil.domain.vectors import VectorRepresentation


class SymbolCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    description: str | None = None


class SymbolResponse(BaseModel):
    id: str
    name: str
    description: str | None
    created_at: str


class VariantCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    description: str | None = None
    vector: VectorRepresentation


class VariantResponse(BaseModel):
    id: str
    symbol_id: str
    name: str
    description: str | None
    vector: VectorRepresentation
    created_at: str


class RecognitionRequest(BaseModel):
    vector: VectorRepresentation
    limit: int = Field(default=5, ge=1, le=20)


class RecognitionCandidate(BaseModel):
    variant_id: str
    symbol_id: str
    variant_name: str
    distance: float
    similarity: float


class RecognitionResponse(BaseModel):
    status: str
    candidates: list[RecognitionCandidate]
    algorithm: str
    note: str
