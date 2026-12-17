from fastapi import FastAPI, HTTPException, status

from carved_sigil.api.schemas import (
    RecognitionCandidate, RecognitionRequest, RecognitionResponse,
    SymbolCreate, SymbolResponse, VariantCreate, VariantResponse,
)
from carved_sigil.catalog.repository import CatalogRepository
from carved_sigil.recognition.matcher import rank_candidates


def create_app(repository: CatalogRepository | None = None) -> FastAPI:
    catalog = repository or CatalogRepository()
    app = FastAPI(
        title="Carved Sigil API",
        version="0.1.0",
        description="Catalog and geometric matching prototype for carved sigils.",
    )
    app.state.catalog = catalog

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.post("/symbols", response_model=SymbolResponse, status_code=status.HTTP_201_CREATED)
    def create_symbol(payload: SymbolCreate):
        return catalog.create_symbol(payload.name, payload.description)

    @app.get("/symbols", response_model=list[SymbolResponse])
    def list_symbols():
        return catalog.list_symbols()

    @app.get("/symbols/{symbol_id}", response_model=SymbolResponse)
    def get_symbol(symbol_id: str):
        symbol = catalog.get_symbol(symbol_id)
        if symbol is None:
            raise HTTPException(status_code=404, detail="Symbol not found")
        return symbol

    @app.post(
        "/symbols/{symbol_id}/variants",
        response_model=VariantResponse,
        status_code=status.HTTP_201_CREATED,
    )
    def create_variant(symbol_id: str, payload: VariantCreate):
        variant = catalog.create_variant(
            symbol_id, payload.name, payload.description, payload.vector
        )
        if variant is None:
            raise HTTPException(status_code=404, detail="Symbol not found")
        return variant

    @app.post("/recognitions", response_model=RecognitionResponse)
    def recognize(payload: RecognitionRequest):
        candidates = rank_candidates(payload.vector, catalog.list_variants(), payload.limit)
        return RecognitionResponse(
            status="no_match" if not candidates else "candidates_found",
            candidates=[RecognitionCandidate(**candidate.__dict__) for candidate in candidates],
            algorithm="symmetric_chamfer_v1",
            note=(
                "Candidates are ranked for human review; a match threshold has not been calibrated. "
                "Similarity is not a probability. Rotation and perspective invariance are not implemented yet."
            ),
        )

    return app


app = create_app()
