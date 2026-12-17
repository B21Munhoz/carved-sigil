"""Baseline geometric matcher based on symmetric Chamfer distance."""

from dataclasses import dataclass
from math import hypot

from carved_sigil.domain.entities import SymbolVariant
from carved_sigil.domain.vectors import VectorRepresentation, normalized_points


@dataclass(frozen=True)
class Match:
    variant_id: str
    symbol_id: str
    variant_name: str
    distance: float
    similarity: float


def _directed_mean_distance(
    source: list[tuple[float, float]], target: list[tuple[float, float]]
) -> float:
    distances = [min(hypot(x - tx, y - ty) for tx, ty in target) for x, y in source]
    return sum(distances) / len(distances)


def symmetric_chamfer_distance(
    left: VectorRepresentation, right: VectorRepresentation
) -> float:
    """Compute a symmetric point-cloud distance after translation/scale normalization."""
    left_points = normalized_points(left)
    right_points = normalized_points(right)
    return (
        _directed_mean_distance(left_points, right_points)
        + _directed_mean_distance(right_points, left_points)
    ) / 2


def rank_candidates(
    query: VectorRepresentation, variants: list[SymbolVariant], limit: int = 5
) -> list[Match]:
    matches = []
    for variant in variants:
        distance = symmetric_chamfer_distance(query, variant.vector)
        matches.append(
            Match(
                variant_id=variant.id,
                symbol_id=variant.symbol_id,
                variant_name=variant.name,
                distance=distance,
                similarity=1.0 / (1.0 + distance),
            )
        )
    return sorted(matches, key=lambda item: item.distance)[:limit]
